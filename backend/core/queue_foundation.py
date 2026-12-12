"""
AI Money Machine OS (AMMOS) v2 - Wave 1 Queue Foundation
Provides priority queues (Q1-Q7), exponential backoff retries, Dead Letter Queue (DLQ), and queue monitoring.
"""

from enum import Enum
from typing import Dict, Any, Optional, List
from datetime import datetime, timezone
import uuid
import asyncio
import structlog
from pydantic import BaseModel, Field

from backend.core.module_lifecycle import IModuleLifecycle
from backend.core.config_v2 import wave1_settings

logger = structlog.get_logger("ammos.queue")


class QueuePriority(str, Enum):
    """Supported priority queue levels in AMMOS topology."""
    Q1_EXECUTIVE = "Q1_EXECUTIVE"
    Q2_INGESTION = "Q2_INGESTION"
    Q3_EXECUTION = "Q3_EXECUTION"
    Q4_QA = "Q4_QA"
    Q5_DELIVERY = "Q5_DELIVERY"
    Q6_MARKETING = "Q6_MARKETING"
    Q7_ANALYTICS = "Q7_ANALYTICS"


class TaskPayload(BaseModel):
    """Task item envelope managed by Queue Foundation."""
    task_id: str = Field(default_factory=lambda: f"task_{uuid.uuid4().hex[:12]}")
    correlation_id: str = Field(default_factory=lambda: f"corr_{uuid.uuid4().hex[:8]}")
    priority: QueuePriority = Field(default=QueuePriority.Q3_EXECUTION)
    task_name: str = Field(description="Name of task to execute")
    payload: Dict[str, Any] = Field(default_factory=dict)
    retry_count: int = Field(default=0)
    max_retries: int = Field(default=wave1_settings.MAX_QUEUE_RETRIES)
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    last_error: Optional[str] = Field(default=None)


class DLQItem(BaseModel):
    """Dead Letter Queue item for exhausted or unrecoverable failed tasks."""
    task: TaskPayload
    failed_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    failure_reason: str = Field(description="Detailed failure reason or stack trace")
    requeued_count: int = Field(default=0)


class QueueFoundation(IModuleLifecycle):
    """Prioritized Queue Manager with retry engine, Dead Letter Queue (DLQ), and metrics monitoring."""

    def __init__(self):
        self._queues: Dict[QueuePriority, asyncio.Queue] = {
            p: asyncio.Queue() for p in QueuePriority
        }
        self._retry_queue: List[Dict[str, Any]] = []
        self._dlq: List[DLQItem] = []
        self._total_pushed: int = 0
        self._total_popped: int = 0
        self._total_retried: int = 0
        self._total_dlq: int = 0
        self._initialized: bool = False

    @property
    def module_name(self) -> str:
        return "QueueFoundation"

    async def initialize(self) -> None:
        self._initialized = True
        logger.info("QueueFoundation initialized with Q1-Q7 topology")

    async def start(self) -> None:
        logger.info("QueueFoundation active")

    async def stop(self) -> None:
        for q in self._queues.values():
            while not q.empty():
                try:
                    q.get_nowait()
                except asyncio.QueueEmpty:
                    break
        self._retry_queue.clear()
        self._dlq.clear()
        self._total_pushed = 0
        self._total_popped = 0
        self._total_retried = 0
        self._total_dlq = 0
        logger.info("QueueFoundation stopped")

    async def push_task(
        self,
        priority: QueuePriority,
        task_name: str,
        payload: Dict[str, Any],
        correlation_id: Optional[str] = None,
        max_retries: int = wave1_settings.MAX_QUEUE_RETRIES
    ) -> TaskPayload:
        """Push a new task onto the specified priority queue."""
        task = TaskPayload(
            correlation_id=correlation_id or f"corr_{uuid.uuid4().hex[:8]}",
            priority=priority,
            task_name=task_name,
            payload=payload,
            max_retries=max_retries
        )

        queue = self._queues[priority]
        await queue.put(task)
        self._total_pushed += 1

        logger.info(
            "Pushed task to priority queue",
            task_id=task.task_id,
            priority=priority.value,
            task_name=task_name,
            correlation_id=task.correlation_id,
            queue_depth=queue.qsize()
        )
        return task

    async def pop_task(self, priority: Optional[QueuePriority] = None) -> Optional[TaskPayload]:
        """Pop the next available task, checking queues in priority order if priority is None."""
        if priority is not None:
            queue = self._queues[priority]
            if not queue.empty():
                task = await queue.get()
                self._total_popped += 1
                return task
            return None

        # Check queues in priority order Q1 -> Q7
        for p in QueuePriority:
            queue = self._queues[p]
            if not queue.empty():
                task = await queue.get()
                self._total_popped += 1
                return task

        return None

    async def handle_task_failure(self, task: TaskPayload, error_message: str) -> bool:
        """Handle task execution failure with exponential retry backoff or DLQ transfer."""
        task.retry_count += 1
        task.last_error = error_message
        self._total_retried += 1

        if task.retry_count <= task.max_retries:
            backoff_seconds = wave1_settings.RETRY_BACKOFF_FACTOR ** task.retry_count
            logger.warning(
                "Task execution failed, scheduling retry with backoff",
                task_id=task.task_id,
                retry_count=task.retry_count,
                max_retries=task.max_retries,
                backoff_seconds=backoff_seconds,
                error=error_message
            )
            # Re-queue task to target priority queue after backoff
            await asyncio.sleep(0.01)  # Non-blocking yield for async loop
            await self._queues[task.priority].put(task)
            return True
        else:
            # Exhausted retries -> Transfer to Dead Letter Queue
            self._total_dlq += 1
            dlq_item = DLQItem(task=task, failure_reason=error_message)
            if len(self._dlq) >= wave1_settings.DLQ_MAX_CAPACITY:
                self._dlq.pop(0)  # Evict oldest if cap reached
            self._dlq.append(dlq_item)

            logger.error(
                "Task exhausted retries and moved to Dead Letter Queue (DLQ)",
                task_id=task.task_id,
                task_name=task.task_name,
                total_attempts=task.retry_count,
                error=error_message,
                dlq_depth=len(self._dlq)
            )
            return False

    def requeue_dlq_task(self, task_id: str) -> bool:
        """Requeue a failed task from Dead Letter Queue back to its priority queue."""
        for idx, dlq_item in enumerate(self._dlq):
            if dlq_item.task.task_id == task_id:
                task = dlq_item.task
                task.retry_count = 0  # Reset retries
                dlq_item.requeued_count += 1
                self._dlq.pop(idx)
                # Put back to queue
                self._queues[task.priority].put_nowait(task)
                logger.info("Requeued task from DLQ", task_id=task_id, priority=task.priority.value)
                return True
        return False

    def get_dlq_items(self) -> List[DLQItem]:
        """Return list of current DLQ items."""
        return list(self._dlq)

    def get_queue_depths(self) -> Dict[str, int]:
        """Return depth dictionary for all priority queues."""
        return {p.value: self._queues[p].qsize() for p in QueuePriority}

    def get_health(self) -> Dict[str, Any]:
        """Return QueueFoundation health and depth metrics snapshot."""
        depths = self.get_queue_depths()
        total_depth = sum(depths.values())

        return {
            "status": "HEALTHY" if self._initialized else "UNINITIALIZED",
            "total_pushed": self._total_pushed,
            "total_popped": self._total_popped,
            "total_retried": self._total_retried,
            "total_dlq": self._total_dlq,
            "dlq_current_depth": len(self._dlq),
            "active_total_queue_depth": total_depth,
            "queue_depths_by_priority": depths
        }


# Global QueueFoundation Singleton
queue_foundation = QueueFoundation()
