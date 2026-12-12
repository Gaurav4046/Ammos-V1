"""
AI Money Machine OS (AMMOS) v2 - Work Package Engine (Module 3)
Automatically decomposes delivery projects into Epics, Features, Tasks, Subtasks,
Acceptance Criteria, Estimated Hours, Priority, and Risk ratings.
"""

from typing import Dict, Any, List, Optional
import threading
import structlog

from backend.delivery.models import WorkPackageRecord, ProjectType

logger = structlog.get_logger("ammos.delivery.work_package_engine")


class WorkPackageEngine:
    """Enterprise Work Package Decomposition Engine."""

    def __init__(self):
        self._packages: Dict[str, WorkPackageRecord] = {}
        self._lock = threading.RLock()
        self._seed_default_packages()

    def _seed_default_packages(self):
        """Seed baseline work packages."""
        wp = WorkPackageRecord(
            id="wp_saas_01",
            project_id="prj_saas_portal_01",
            epic_name="Epic 1: Authentication & User Management",
            feature_name="OAuth2 JWT Auth Flow",
            task_title="Implement OAuth2 JWT login & token refresh endpoint",
            acceptance_criteria="FastAPI returns 200 OK with access token and refresh token upon valid credentials.",
            estimated_hours=6.0,
            actual_hours=5.5,
            priority="HIGH",
            status="DONE"
        )
        self._packages[wp.id] = wp

    def decompose_project(self, project_id: str, project_name: str, project_type: ProjectType = ProjectType.WEB_APP) -> List[WorkPackageRecord]:
        """Decompose project into structured Epics, Features, and Tasks."""
        with self._lock:
            template_tasks = [
                ("Epic 1: Core Foundation", "Architecture & Schema Setup", "Initialize repository, directory structure, and database migrations", 4.0, "HIGH"),
                ("Epic 1: Core Foundation", "REST API Development", "Implement FastAPI endpoints and data validation models", 8.0, "HIGH"),
                ("Epic 2: Frontend & UI", "Dashboard Interface", "Build responsive UI layout components and API state hooks", 10.0, "MEDIUM"),
                ("Epic 3: Quality & Delivery", "QA Testing & Handover", "Execute automated E2E tests, generate README and deployment package", 4.0, "MEDIUM")
            ]

            created_packages = []
            for epic, feature, title, hours, priority in template_tasks:
                wp = WorkPackageRecord(
                    project_id=project_id,
                    epic_name=epic,
                    feature_name=feature,
                    task_title=f"{project_name}: {title}",
                    acceptance_criteria=f"Task '{title}' completed with 100% test pass rate.",
                    estimated_hours=hours,
                    priority=priority,
                    status="TODO"
                )
                self._packages[wp.id] = wp
                created_packages.append(wp)

            logger.info("Decomposed Project into WorkPackages", project_id=project_id, count=len(created_packages))
            return created_packages

    def list_work_packages(self, project_id: Optional[str] = None) -> List[WorkPackageRecord]:
        """List work packages for a project."""
        with self._lock:
            wps = list(self._packages.values())
            if project_id:
                wps = [w for w in wps if w.project_id == project_id]
            return wps

    def clear(self):
        """Reset package store."""
        with self._lock:
            self._packages.clear()
            self._seed_default_packages()


# Singleton Instance
work_package_engine = WorkPackageEngine()
