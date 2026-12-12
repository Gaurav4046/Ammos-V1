"""
AI Money Machine OS (AMMOS) - Native Scheduler Service
Version: 1.0
Orchestrates daily operational execution cycles (Morning, Midday, EOD) natively in Python backend.
Pushes scheduled jobs into Q4_SCHEDULED Queue.
"""

from typing import Dict, Any, List
from datetime import datetime
from backend.services.queue_manager import queue_manager
from backend.constants import QueueCategory
from backend.logging import logger, get_correlation_id


class NativeSchedulerService:
    """Native Cron & Operational Scheduler"""

    async def trigger_morning_health_cycle() -> Dict[str, Any]:
        """Trigger Daily Morning Health & Baseline Check Cycle."""
        corr_id = get_correlation_id()
        task = await queue_manager.push_task(
            queue_name=QueueCategory.Q4_SCHEDULED.value,
            task_name="MORNING_HEALTH_CYCLE",
            payload={"cycle_type": "MORNING", "triggered_at": datetime.utcnow().isoformat() + "Z"},
            correlation_id=corr_id,
        )
        logger.info("Morning operational cycle scheduled", correlation_id=corr_id)
        return task

    async def trigger_eod_reconciliation_cycle() -> Dict[str, Any]:
        """Trigger End-Of-Day Financial & KPI Summary Cycle."""
        corr_id = get_correlation_id()
        task = await queue_manager.push_task(
            queue_name=QueueCategory.Q4_SCHEDULED.value,
            task_name="EOD_RECONCILIATION_CYCLE",
            payload={"cycle_type": "EOD", "triggered_at": datetime.utcnow().isoformat() + "Z"},
            correlation_id=corr_id,
        )
        logger.info("EOD reconciliation cycle scheduled", correlation_id=corr_id)
        return task


# Global Scheduler Singleton
scheduler_service = NativeSchedulerService()
