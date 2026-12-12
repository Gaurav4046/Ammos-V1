"""
AI Money Machine OS (AMMOS) v2 - Follow-up Engine
Automates follow-up scheduling, priority escalation, reminder alerts, and missed follow-up detection.
"""

from typing import Dict, Any, List, Optional
import threading
from datetime import datetime, timezone, timedelta
import structlog

from backend.revops.models import FollowupTask

logger = structlog.get_logger("ammos.revops.followup")


class FollowupEngine:
    """Automated Client Touchpoint & Escalation Engine."""

    def __init__(self):
        self._tasks: Dict[str, FollowupTask] = {}
        self._lock = threading.RLock()
        self._seed_default_tasks()

    def _seed_default_tasks(self):
        """Initial production seed (starts empty for clean business operations)."""
        pass

    def schedule_followup(
        self,
        client_id: str,
        title: str,
        deal_id: Optional[str] = None,
        priority: str = "MEDIUM",
        days_from_now: int = 3,
        next_action: Optional[str] = None
    ) -> FollowupTask:
        """Schedule a new follow-up touchpoint."""
        with self._lock:
            scheduled_dt = datetime.now(timezone.utc) + timedelta(days=days_from_now)
            reminder_dt = scheduled_dt - timedelta(hours=12)
            
            task = FollowupTask(
                client_id=client_id,
                deal_id=deal_id,
                title=title,
                priority=priority.upper(),
                status="PENDING",
                scheduled_at=scheduled_dt.isoformat(),
                reminder_at=reminder_dt.isoformat(),
                next_action=next_action
            )
            self._tasks[task.id] = task
            logger.info("Scheduled follow-up task", task_id=task.id, client_id=client_id, scheduled_at=task.scheduled_at)
            return task

    def list_pending_followups(self, client_id: Optional[str] = None) -> List[FollowupTask]:
        """List active pending follow-up tasks."""
        with self._lock:
            tasks = [t for t in self._tasks.values() if t.status == "PENDING"]
            if client_id:
                tasks = [t for t in tasks if t.client_id == client_id]
            return tasks

    def detect_missed_and_escalate(self) -> List[FollowupTask]:
        """Scan for overdue follow-ups, flag as missed, and escalate priority."""
        with self._lock:
            now = datetime.now(timezone.utc)
            escalated_tasks = []
            
            for task in self._tasks.values():
                if task.status == "PENDING":
                    try:
                        scheduled_dt = datetime.fromisoformat(task.scheduled_at)
                        if scheduled_dt < now:
                            task.status = "OVERDUE"
                            task.escalated = True
                            task.escalation_level += 1
                            if task.priority == "LOW":
                                task.priority = "MEDIUM"
                            elif task.priority == "MEDIUM":
                                task.priority = "HIGH"
                            elif task.priority == "HIGH":
                                task.priority = "URGENT"
                            
                            escalated_tasks.append(task)
                            logger.warning(
                                "Follow-up task overdue & escalated",
                                task_id=task.id,
                                client_id=task.client_id,
                                new_priority=task.priority,
                                level=task.escalation_level
                            )
                    except Exception as e:
                        logger.error("Error evaluating task schedule", task_id=task.id, error=str(e))
                        
            return escalated_tasks

    def complete_followup(self, task_id: str) -> bool:
        """Mark a follow-up task as completed."""
        with self._lock:
            task = self._tasks.get(task_id)
            if task:
                task.status = "COMPLETED"
                logger.info("Completed follow-up task", task_id=task_id)
                return True
            return False

    def clear(self):
        """Reset task store."""
        with self._lock:
            self._tasks.clear()
            self._seed_default_tasks()


# Singleton Instance
followup_engine = FollowupEngine()
