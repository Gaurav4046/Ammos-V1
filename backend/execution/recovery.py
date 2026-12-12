"""
AI Money Machine OS (AMMOS) v2 - Wave 5 Retry, Resume & Failure Recovery Engines
Provides task retry management, state checkpoint resumption, and failure recovery handlers.
"""

from typing import Dict, Any, Optional, Tuple
import structlog

from backend.execution.models import ExecutionTask, ExecutionRecord, ExecutionStatus

logger = structlog.get_logger("ammos.execution.recovery")


class RetryResumeEngine:
    """Manages task retry limits and state resumption checkpoints."""

    MAX_RETRIES: int = 3

    def evaluate_retry(self, task: ExecutionTask, error: Exception) -> Tuple[bool, str]:
        """
        Evaluate if a task can be retried.
        Return Tuple[should_retry: bool, reason: str].
        """
        if task.retry_count < self.MAX_RETRIES:
            task.retry_count += 1
            task.status = "PENDING"
            reason = f"Retry attempt {task.retry_count}/{self.MAX_RETRIES} initiated following error: {str(error)}"
            logger.info("Task retry approved", task_id=task.task_id, attempt=task.retry_count)
            return True, reason

        reason = f"Max retry limit ({self.MAX_RETRIES}) exceeded for task {task.task_id}."
        logger.warning("Task retry limit reached", task_id=task.task_id)
        return False, reason

    def resume_execution(self, record: ExecutionRecord) -> bool:
        """Resume execution from last pending task."""
        if record.status in (ExecutionStatus.WAITING_USER_ACTION, ExecutionStatus.FAILED):
            record.status = ExecutionStatus.RESUMED
            logger.info("Resumed execution record", execution_id=record.id)
            return True
        return False


class FailureRecoveryEngine:
    """Handles execution failure recovery and fallback degradation."""

    def handle_failure(self, record: ExecutionRecord, failed_task: ExecutionTask, error_message: str) -> None:
        """Process execution failure state transition."""
        failed_task.status = "FAILED"
        failed_task.output_log = f"ERROR: {error_message}"
        record.status = ExecutionStatus.FAILED
        record.error_log = f"Execution failed at task '{failed_task.name}': {error_message}"
        logger.error("Execution failed", execution_id=record.id, task_name=failed_task.name, error=error_message)
