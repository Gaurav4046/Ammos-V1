"""
AI Money Machine OS (AMMOS) v2 - Bug & Issue Management Engine (Module 8)
Tracks defects, severity, root causes, fix descriptions, regression status, and resolution time.
"""

from typing import Dict, Any, List, Optional
import threading
import structlog

from backend.delivery.models import DeliveryBugRecord

logger = structlog.get_logger("ammos.delivery.bug_manager")


class BugManagerEngine:
    """Enterprise Bug & Defect Management Engine."""

    def __init__(self):
        self._bugs: Dict[str, DeliveryBugRecord] = {}
        self._lock = threading.RLock()

    def report_bug(
        self,
        project_id: str,
        title: str,
        severity: str = "MEDIUM",
        root_cause: str = "Unchecked edge case in input parser.",
        is_regression: bool = False
    ) -> DeliveryBugRecord:
        """Report a defect or issue against a project."""
        with self._lock:
            bug = DeliveryBugRecord(
                project_id=project_id,
                title=title,
                severity=severity,
                root_cause=root_cause,
                is_regression=is_regression,
                status="OPEN"
            )
            self._bugs[bug.id] = bug
            logger.info("Reported Delivery Bug", bug_id=bug.id, title=title, severity=severity)
            return bug

    def resolve_bug(self, bug_id: str, fix_description: str) -> bool:
        """Mark bug as resolved with fix description."""
        with self._lock:
            bug = self._bugs.get(bug_id)
            if bug:
                bug.fix_description = fix_description
                bug.status = "RESOLVED"
                logger.info("Resolved Delivery Bug", bug_id=bug_id)
                return True
            return False

    def list_bugs(self, project_id: Optional[str] = None) -> List[DeliveryBugRecord]:
        """List defects for project."""
        with self._lock:
            bugs = list(self._bugs.values())
            if project_id:
                bugs = [b for b in bugs if b.project_id == project_id]
            return bugs

    def clear(self):
        """Reset bug store."""
        with self._lock:
            self._bugs.clear()


# Singleton Instance
bug_manager_engine = BugManagerEngine()
