"""
AI Money Machine OS (AMMOS) v2 - Wave 5 Progress Tracker & Execution Metrics Engine
Calculates execution progress percentages, task throughput, agent utilization, and duration metrics.
"""

from typing import Dict, Any, List
from datetime import datetime, timezone
import structlog

from backend.execution.models import ExecutionRecord, ExecutionTask

logger = structlog.get_logger("ammos.execution.metrics")


class ProgressTracker:
    """Computes overall execution progress percentage (0.0% to 100.0%)."""

    def calculate_progress(self, tasks: List[ExecutionTask]) -> float:
        """Calculate weighted overall progress."""
        if not tasks:
            return 0.0

        total_progress = sum(t.progress_percent for t in tasks)
        overall = round(total_progress / len(tasks), 2)
        logger.debug("Calculated progress", overall_percent=overall, task_count=len(tasks))
        return overall


class ExecutionMetricsEngine:
    """Computes execution duration, task success rate, agent utilization, and throughput."""

    def compute_metrics(self, record: ExecutionRecord) -> Dict[str, Any]:
        """Compute metrics payload for execution record."""
        tasks = record.plan.tasks
        total_tasks = len(tasks)
        completed_tasks = sum(1 for t in tasks if t.status == "COMPLETED")
        failed_tasks = sum(1 for t in tasks if t.status == "FAILED")

        success_rate = round((completed_tasks / total_tasks * 100.0) if total_tasks > 0 else 0.0, 2)

        # Agent utilization
        assigned_agents = list(set(t.assigned_agent_id for t in tasks if t.assigned_agent_id))

        # Duration
        duration_seconds = 0.0
        if record.started_at:
            start_dt = datetime.fromisoformat(record.started_at)
            end_dt = datetime.fromisoformat(record.completed_at) if record.completed_at else datetime.now(timezone.utc)
            duration_seconds = round((end_dt - start_dt).total_seconds(), 2)

        metrics = {
            "total_tasks": total_tasks,
            "completed_tasks": completed_tasks,
            "failed_tasks": failed_tasks,
            "success_rate_percent": success_rate,
            "total_artifacts_produced": len(record.artifacts),
            "unique_agents_utilized": len(assigned_agents),
            "assigned_agents": assigned_agents,
            "duration_seconds": duration_seconds
        }

        record.overall_metrics = metrics
        logger.debug("Computed execution metrics", execution_id=record.id, success_rate=success_rate)
        return metrics
