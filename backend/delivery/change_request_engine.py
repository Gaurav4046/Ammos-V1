"""
AI Money Machine OS (AMMOS) v2 - Change Request Engine (Module 7)
Tracks scope, cost, and timeline change requests with automated impact analysis.
"""

from typing import Dict, Any, List, Optional
import threading
import structlog

from backend.delivery.models import ChangeRequestRecord

logger = structlog.get_logger("ammos.delivery.change_request_engine")


class ChangeRequestEngine:
    """Enterprise Change Request Engine."""

    def __init__(self):
        self._requests: Dict[str, ChangeRequestRecord] = {}
        self._lock = threading.RLock()

    def create_change_request(
        self,
        project_id: str,
        title: str,
        scope_impact: str,
        requested_by: str = "CLIENT",
        timeline_impact_days: int = 2,
        cost_impact_usd: float = 500.0
    ) -> ChangeRequestRecord:
        """Create change request entry."""
        with self._lock:
            cr = ChangeRequestRecord(
                project_id=project_id,
                title=title,
                requested_by=requested_by,
                scope_impact=scope_impact,
                timeline_impact_days=timeline_impact_days,
                cost_impact_usd=cost_impact_usd,
                status="PENDING"
            )
            self._requests[cr.id] = cr
            logger.info("Created ChangeRequestRecord", cr_id=cr.id, title=title, cost_impact=cost_impact_usd)
            return cr

    def review_change_request(self, cr_id: str, approved: bool) -> bool:
        """Approve or reject change request."""
        with self._lock:
            cr = self._requests.get(cr_id)
            if cr:
                cr.status = "APPROVED" if approved else "REJECTED"
                logger.info("Reviewed Change Request", cr_id=cr_id, status=cr.status)
                return True
            return False

    def list_change_requests(self, project_id: Optional[str] = None) -> List[ChangeRequestRecord]:
        """List change requests."""
        with self._lock:
            crs = list(self._requests.values())
            if project_id:
                crs = [c for c in crs if c.project_id == project_id]
            return crs

    def clear(self):
        """Reset store."""
        with self._lock:
            self._requests.clear()


# Singleton Instance
change_request_engine = ChangeRequestEngine()
