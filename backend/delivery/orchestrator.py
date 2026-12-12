"""
AI Money Machine OS (AMMOS) v2 - Delivery Orchestrator Engine (Module 1)
Manages the end-to-end delivery lifecycle, milestones, resource allocation,
progress calculation, and completion state machine.
"""

from typing import Dict, Any, List, Optional
import threading
from datetime import datetime, timezone
import structlog

from backend.delivery.models import DeliveryProjectRecord, DeliveryStatus, ProjectType

logger = structlog.get_logger("ammos.delivery.orchestrator")


class DeliveryOrchestratorEngine:
    """Enterprise Autonomous Delivery Orchestrator Engine."""

    def __init__(self):
        self._projects: Dict[str, DeliveryProjectRecord] = {}
        self._lock = threading.RLock()
        self._seed_default_projects()

    def _seed_default_projects(self):
        """Initial production seed (starts empty for clean business operations)."""
        pass

    def create_project(
        self,
        project_name: str,
        project_type: ProjectType = ProjectType.WEB_APP,
        opportunity_id: Optional[str] = None,
        client_id: Optional[str] = None
    ) -> DeliveryProjectRecord:
        """Create new delivery project."""
        with self._lock:
            prj = DeliveryProjectRecord(
                opportunity_id=opportunity_id,
                client_id=client_id,
                project_name=project_name,
                project_type=project_type,
                status=DeliveryStatus.PLANNED,
                progress_percent=0.0
            )
            self._projects[prj.id] = prj
            logger.info("Created DeliveryProjectRecord", project_id=prj.id, name=project_name, type=project_type.value)
            return prj

    def get_project(self, project_id: str) -> Optional[DeliveryProjectRecord]:
        """Fetch project by ID."""
        with self._lock:
            return self._projects.get(project_id)

    def list_projects(self, status: Optional[DeliveryStatus] = None) -> List[DeliveryProjectRecord]:
        """List all delivery projects, optionally filtered by status."""
        with self._lock:
            prjs = list(self._projects.values())
            if status:
                prjs = [p for p in prjs if p.status == status]
            return prjs

    def update_progress(self, project_id: str, progress_percent: float, new_status: Optional[DeliveryStatus] = None) -> bool:
        """Update delivery project progress % and transition status."""
        with self._lock:
            prj = self._projects.get(project_id)
            if not prj:
                return False
            prj.progress_percent = round(min(100.0, max(0.0, progress_percent)), 1)
            if new_status:
                prj.status = new_status
            if prj.progress_percent >= 100.0 and prj.status != DeliveryStatus.COMPLETED:
                prj.status = DeliveryStatus.COMPLETED
                prj.actual_completion_date = datetime.now(timezone.utc).isoformat()
            logger.info("Updated Delivery Project Progress", project_id=project_id, progress=prj.progress_percent, status=prj.status.value)
            return True

    def clear(self):
        """Reset project store."""
        with self._lock:
            self._projects.clear()
            self._seed_default_projects()


# Singleton Instance
delivery_orchestrator_engine = DeliveryOrchestratorEngine()
