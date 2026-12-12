"""
AI Money Machine OS (AMMOS) - Native Retry Engine & Dead Letter Queue (DLQ) Manager
Version: 1.0
Implements Exponential Backoff algorithm and DLQ migration (Q6 Retry -> Q7 Manual Review DLQ).
"""

import math
from typing import Dict, Any
from backend.services.queue_manager import queue_manager
from backend.constants import QueueCategory
from backend.logging import logger


class NativeRetryEngine:
    """Retry Engine & Dead Letter Queue Handler"""

    def __init__(self, max_retries: int = 3, base_delay_seconds: float = 2.0):
        self.max_retries = max_retries
        self.base_delay_seconds = base_delay_seconds

    def calculate_backoff_seconds(self, retry_count: int) -> float:
        """Calculate exponential backoff delay: base * 2^(retry_count)"""
        return self.base_delay_seconds * (2 ** retry_count)

    async def handle_failed_task(self, task_data: Dict[str, Any], error_reason: str) -> Dict[str, Any]:
        """Process a failed task: retry via Q6 or migrate to Q7 Dead Letter Queue."""
        retry_count = task_data.get("retry_count", 0) + 1
        task_data["retry_count"] = retry_count
        task_data["last_error"] = error_reason

        if retry_count <= self.max_retries:
            backoff_delay = self.calculate_backoff_seconds(retry_count)
            task_data["status"] = "RETRYING"
            logger.warning(
                "Task failed. Scheduling retry via Q6_RETRY",
                task_id=task_data["task_id"],
                retry_count=retry_count,
                backoff_delay=backoff_delay,
                error=error_reason,
            )
            # Re-enqueue into Q6 Retry Queue
            await queue_manager.push_task(
                queue_name=QueueCategory.Q6_RETRY.value,
                task_name=task_data["task_name"],
                payload=task_data["payload"],
                correlation_id=task_data.get("correlation_id"),
                workflow_id=task_data.get("workflow_id"),
            )
        else:
            # Max retries exceeded -> Migrate to Q7 Manual Review / DLQ
            task_data["status"] = "DEAD_LETTER"
            logger.error(
                "Max retries exceeded. Migrating task to Q7_MANUAL_REVIEW (DLQ)",
                task_id=task_data["task_id"],
                retry_count=retry_count,
                error=error_reason,
            )
            await queue_manager.push_task(
                queue_name=QueueCategory.Q7_MANUAL_REVIEW.value,
                task_name=task_data["task_name"],
                payload=task_data["payload"],
                correlation_id=task_data.get("correlation_id"),
                workflow_id=task_data.get("workflow_id"),
            )

        return task_data


# Global Retry Engine Singleton
retry_engine = NativeRetryEngine()
