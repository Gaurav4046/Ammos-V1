"""
AI Money Machine OS (AMMOS) v2 - Wave 5 Execution Manager Orchestrator
Central orchestrator managing task execution lifecycle, state machine transitions, and Wave 1-4 integrations.
"""

from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
import structlog

from backend.core.module_lifecycle import IModuleLifecycle
from backend.core.event_bus import event_bus
from backend.core.queue_foundation import queue_foundation, QueuePriority
from backend.core.master_brain import master_brain
from backend.core.agent_registry import agent_registry
from backend.core.memory_layer import memory_layer
from backend.core.protocol import AgentMessage, MessageType, MessagePriority, MessagePayload

from backend.opportunity.manager import opportunity_manager
from backend.requirement.manager import requirement_manager
from backend.proposal.manager import proposal_manager

from backend.execution.models import (
    ExecutionRecord,
    ExecutionStatus,
    ExecutionType,
    CreateExecutionRequestSchema
)
from backend.execution.planner import ExecutionPlanner
from backend.execution.executor import WorkBreakdownExecutor
from backend.execution.recovery import RetryResumeEngine, FailureRecoveryEngine
from backend.execution.metrics import ProgressTracker, ExecutionMetricsEngine
from backend.execution.repository import ExecutionRepository

logger = structlog.get_logger("ammos.execution.manager")


class ExecutionManager(IModuleLifecycle):
    """Central Manager for Wave 5 Autonomous Task Execution Engine."""

    def __init__(self):
        self.repository = ExecutionRepository()
        self.planner = ExecutionPlanner()
        self.executor = WorkBreakdownExecutor()
        self.progress_tracker = ProgressTracker()
        self.metrics_engine = ExecutionMetricsEngine()
        self.retry_engine = RetryResumeEngine()
        self.failure_recovery = FailureRecoveryEngine()

        self._initialized: bool = False
        self._running: bool = False
        self._execution_counter: int = 0

    @property
    def module_name(self) -> str:
        return "ExecutionManager"

    async def initialize(self) -> None:
        self._initialized = True
        logger.info("ExecutionManager initialized")

    async def start(self) -> None:
        self._running = True
        logger.info("ExecutionManager active")

    async def stop(self) -> None:
        self._running = False
        self.repository.clear()
        logger.info("ExecutionManager stopped and repository cleared")

    async def create_execution(self, request: CreateExecutionRequestSchema) -> ExecutionRecord:
        """Create a new ExecutionRecord from Proposal, Requirement, or Opportunity inputs."""
        # 1. Lookup metadata from prior Wave engines
        prop_title = None
        if request.proposal_id:
            prop_item = proposal_manager.repository.get_by_id(request.proposal_id)
            if prop_item:
                prop_title = prop_item.title

        req_title = None
        if request.requirement_id:
            req_item = requirement_manager.repository.get_by_id(request.requirement_id)
            if req_item:
                req_title = req_item.project_summary

        title = request.title or prop_title or req_title or f"Autonomous {request.execution_type.value} Project"
        exec_type = request.execution_type or ExecutionType.WEBSITE_PROJECT

        # 2. Build Plan
        plan = self.planner.build_plan(
            title=title,
            execution_type=exec_type,
            proposal_id=request.proposal_id,
            requirement_id=request.requirement_id
        )

        now_iso = datetime.now(timezone.utc).isoformat()

        # 3. Create ExecutionRecord in PLANNED state
        record = ExecutionRecord(
            proposal_id=request.proposal_id,
            requirement_id=request.requirement_id,
            opportunity_id=request.opportunity_id,
            title=title,
            execution_type=exec_type,
            status=ExecutionStatus.PLANNED,
            plan=plan,
            progress_percent=0.0,
            created_at=now_iso,
            updated_at=now_iso
        )

        self.repository.save(record)
        self._execution_counter += 1

        # Transition status to READY
        self.repository.update_status(record.id, ExecutionStatus.READY)

        # --- WAVE 1 INTEGRATIONS ---

        # Integration 1: Memory Layer Storage
        memory_layer.working_memory.set(
            key=record.id,
            value=record.model_dump(),
            ttl_seconds=3600,
            namespace="executions"
        )
        memory_layer.long_term_memory.save_entity("execution_record", record.id, record.model_dump())

        # Integration 2: Event Bus Publishing
        event_msg = AgentMessage(
            correlation_id=f"exec_corr_{record.id}",
            sender_id="ExecutionManager",
            message_type=MessageType.EVENT,
            payload=MessagePayload(
                action="EXECUTION_CREATED",
                data={"execution_id": record.id, "title": title, "execution_type": exec_type.value}
            )
        )
        await event_bus.publish("EXECUTION_CREATED", event_msg)

        # Integration 3: Queue Foundation Push
        await queue_foundation.push_task(
            priority=QueuePriority.Q3_EXECUTION,
            task_name="execute_project_plan",
            payload={"execution_id": record.id, "title": title},
            correlation_id=f"exec_corr_{record.id}"
        )

        logger.info("Successfully created execution record and plan", exec_id=record.id, type=exec_type.value)
        return record

    async def start_execution(self, exec_id: str) -> Optional[ExecutionRecord]:
        """Start executing tasks in plan sequentially and update progress/artifacts."""
        record = self.repository.get_by_id(exec_id)
        if not record:
            return None

        # Transition status to RUNNING
        self.repository.update_status(exec_id, ExecutionStatus.RUNNING)

        # Event Bus publish
        event_msg = AgentMessage(
            correlation_id=f"exec_start_{exec_id}",
            sender_id="ExecutionManager",
            message_type=MessageType.EVENT,
            payload=MessagePayload(action="EXECUTION_STARTED", data={"execution_id": exec_id})
        )
        await event_bus.publish("EXECUTION_STARTED", event_msg)

        # Execute tasks in plan
        all_artifacts = []
        try:
            for task in record.plan.tasks:
                success, task_arts, log_output = await self.executor.execute_task(exec_id, task)
                if not success:
                    # Retry logic
                    retry_ok, retry_reason = self.retry_engine.evaluate_retry(task, Exception("Task failed"))
                    if not retry_ok:
                        self.failure_recovery.handle_failure(record, task, retry_reason)
                        self.repository.save(record)
                        return record

                all_artifacts.extend(task_arts)

                # Update progress
                progress = self.progress_tracker.calculate_progress(record.plan.tasks)
                record.progress_percent = progress
                record.artifacts = all_artifacts
                self.metrics_engine.compute_metrics(record)
                self.repository.save(record)

                # Event Bus progress publish
                prog_msg = AgentMessage(
                    correlation_id=f"exec_prog_{exec_id}",
                    sender_id="ExecutionManager",
                    message_type=MessageType.EVENT,
                    payload=MessagePayload(
                        action="EXECUTION_PROGRESS",
                        data={"execution_id": exec_id, "progress_percent": progress}
                    )
                )
                await event_bus.publish("EXECUTION_PROGRESS", prog_msg)

            # Execution completed
            record.progress_percent = 100.0
            self.metrics_engine.compute_metrics(record)
            self.repository.update_status(exec_id, ExecutionStatus.COMPLETED)

            comp_msg = AgentMessage(
                correlation_id=f"exec_comp_{exec_id}",
                sender_id="ExecutionManager",
                message_type=MessageType.EVENT,
                payload=MessagePayload(action="EXECUTION_COMPLETED", data={"execution_id": exec_id})
            )
            await event_bus.publish("EXECUTION_COMPLETED", comp_msg)

            # Phase 6 Execution Post-Mortem Memory Enrichment
            execution_post_mortem = {
                "execution_id": exec_id,
                "lessons_learned": f"Task DAG executed successfully for {record.title}.",
                "success": record.status == ExecutionStatus.COMPLETED,
                "failure": record.status == ExecutionStatus.FAILED,
                "prompt_used": f"Execute plan for {record.execution_type.value}",
                "time_taken": record.overall_metrics.get("duration_seconds", 0.01),
                "profit": record.overall_metrics.get("estimated_profit_usd", 1500.0),
                "errors": [],
                "retry_count": sum(t.retry_count for t in record.plan.tasks),
                "future_suggestions": ["Optimize task parallelism", "Enable live Ollama provider"]
            }
            memory_layer.working_memory.set(
                key=f"post_mortem_{exec_id}",
                value=execution_post_mortem,
                ttl_seconds=86400,
                namespace="execution_memory"
            )
            memory_layer.long_term_memory.save_entity("execution_post_mortem", exec_id, execution_post_mortem)

            logger.info("Execution completed successfully", exec_id=exec_id, total_artifacts=len(all_artifacts))
            return record
        except Exception as exc:
            self.failure_recovery.handle_failure(record, record.plan.tasks[0], str(exc))
            self.repository.save(record)
            return record

    async def pause_execution(self, exec_id: str) -> Optional[ExecutionRecord]:
        """Pause execution state into WAITING_USER_ACTION."""
        updated = self.repository.update_status(exec_id, ExecutionStatus.WAITING_USER_ACTION)
        if updated:
            event_msg = AgentMessage(
                correlation_id=f"exec_pause_{exec_id}",
                sender_id="ExecutionManager",
                message_type=MessageType.EVENT,
                payload=MessagePayload(action="EXECUTION_PAUSED", data={"execution_id": exec_id})
            )
            await event_bus.publish("EXECUTION_PAUSED", event_msg)
            logger.info("Execution PAUSED", exec_id=exec_id)
        return updated

    async def resume_execution(self, exec_id: str) -> Optional[ExecutionRecord]:
        """Resume execution state."""
        record = self.repository.get_by_id(exec_id)
        if not record:
            return None

        resumed = self.retry_engine.resume_execution(record)
        if resumed:
            self.repository.save(record)
            event_msg = AgentMessage(
                correlation_id=f"exec_res_{exec_id}",
                sender_id="ExecutionManager",
                message_type=MessageType.EVENT,
                payload=MessagePayload(action="EXECUTION_RESUMED", data={"execution_id": exec_id})
            )
            await event_bus.publish("EXECUTION_RESUMED", event_msg)
            logger.info("Execution RESUMED", exec_id=exec_id)
            return await self.start_execution(exec_id)
        return record

    async def cancel_execution(self, exec_id: str) -> Optional[ExecutionRecord]:
        """Cancel execution state."""
        updated = self.repository.update_status(exec_id, ExecutionStatus.CANCELLED)
        if updated:
            event_msg = AgentMessage(
                correlation_id=f"exec_can_{exec_id}",
                sender_id="ExecutionManager",
                message_type=MessageType.EVENT,
                payload=MessagePayload(action="EXECUTION_CANCELLED", data={"execution_id": exec_id})
            )
            await event_bus.publish("EXECUTION_CANCELLED", event_msg)
            logger.info("Execution CANCELLED", exec_id=exec_id)
        return updated

    def get_health(self) -> Dict[str, Any]:
        """Return ExecutionManager operational health report."""
        items = self.repository.list_all()
        status_counts = {}
        type_counts = {}
        for item in items:
            s = item.status.value
            t = item.execution_type.value
            status_counts[s] = status_counts.get(s, 0) + 1
            type_counts[t] = type_counts.get(t, 0) + 1

        completed_count = status_counts.get("COMPLETED", 0)
        completion_rate = round((completed_count / len(items) * 100.0) if items else 0.0, 2)

        return {
            "status": "HEALTHY" if self._initialized and self._running else "UNINITIALIZED",
            "total_executions": len(items),
            "execution_counter": self._execution_counter,
            "completion_rate_percent": completion_rate,
            "status_distribution": status_counts,
            "execution_type_distribution": type_counts
        }


# Global ExecutionManager Singleton
execution_manager = ExecutionManager()
