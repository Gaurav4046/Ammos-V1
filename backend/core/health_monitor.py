"""
AI Money Machine OS (AMMOS) v2 - Wave 1 Health Monitoring System
Aggregates health reports across Master Brain, Agent Registry, Event Bus, Queue Foundation, and Memory Layer.
"""

from enum import Enum
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
import structlog
from pydantic import BaseModel, Field

from backend.core.module_lifecycle import IModuleLifecycle, lifecycle_manager

logger = structlog.get_logger("ammos.health_monitor")


class SystemHealthLevel(str, Enum):
    """Overall system operational status indicator."""
    GREEN = "GREEN"      # 100% Healthy across all modules
    YELLOW = "YELLOW"    # Non-critical component degraded or high queue depth
    RED = "RED"          # Critical module failed or offline


class ComponentHealthStatus(BaseModel):
    """Detailed health status report for a single system component."""
    component_name: str
    status: str
    details: Dict[str, Any] = Field(default_factory=dict)
    checked_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class SystemHealthOverview(BaseModel):
    """Aggregated health overview report for the complete AMMOS environment."""
    overall_health: SystemHealthLevel
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    component_count: int
    healthy_count: int
    degraded_count: int
    components: List[ComponentHealthStatus] = Field(default_factory=list)


class HealthMonitor(IModuleLifecycle):
    """Central Health Monitor aggregating status across all system modules."""

    def __init__(self):
        self._initialized: bool = False

    @property
    def module_name(self) -> str:
        return "HealthMonitor"

    async def initialize(self) -> None:
        self._initialized = True
        logger.info("HealthMonitor initialized")

    async def start(self) -> None:
        logger.info("HealthMonitor active")

    async def stop(self) -> None:
        logger.info("HealthMonitor stopped")

    def check_system_health(self) -> SystemHealthOverview:
        """Perform comprehensive health inspection across all lifecycle modules."""
        aggregated = lifecycle_manager.get_aggregated_health()
        modules_report = aggregated.get("modules", {})

        components_list = []
        healthy_count = 0
        degraded_count = 0

        for name, report in modules_report.items():
            status_str = report.get("status", "UNKNOWN")
            is_ok = status_str in ("HEALTHY", "OK", "GREEN", "READY")
            if is_ok:
                healthy_count += 1
            else:
                degraded_count += 1

            components_list.append(
                ComponentHealthStatus(
                    component_name=name,
                    status=status_str,
                    details=report
                )
            )

        if degraded_count == 0:
            overall = SystemHealthLevel.GREEN
        elif healthy_count > 0:
            overall = SystemHealthLevel.YELLOW
        else:
            overall = SystemHealthLevel.RED

        overview = SystemHealthOverview(
            overall_health=overall,
            component_count=len(components_list),
            healthy_count=healthy_count,
            degraded_count=degraded_count,
            components=components_list
        )

        logger.info(
            "System health check completed",
            overall_health=overall.value,
            healthy=healthy_count,
            degraded=degraded_count
        )
        return overview

    def get_health(self) -> Dict[str, Any]:
        """Return self health status for HealthMonitor component."""
        return {
            "status": "HEALTHY" if self._initialized else "UNINITIALIZED",
            "last_check_timestamp": datetime.now(timezone.utc).isoformat()
        }


# Global HealthMonitor Singleton
health_monitor = HealthMonitor()
