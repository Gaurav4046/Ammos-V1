"""
AI Money Machine OS (AMMOS) v2 - Capability Resource Planner
Evaluates active queue depth, agent availability %, human availability %, and turnaround deadlines before accepting project acquisition.
"""

from typing import Dict, Any, Optional
import structlog

from backend.capability.models import ResourceWorkloadState

logger = structlog.get_logger("ammos.capability.resource_planner")


class CapabilityResourcePlanner:
    """Evaluates systemic workload and capacity before accepting new work."""

    def evaluate_resource_capacity(
        self,
        estimated_delivery_hours: float = 4.0,
        active_projects_count: int = 2,
        max_concurrent_projects: int = 10,
        agent_availability_pct: float = 90.0,
        human_availability_pct: float = 85.0
    ) -> ResourceWorkloadState:
        """Evaluate real-time capacity and workload state."""
        queue_depth = max(0, active_projects_count - 1)

        # Capacity Rule Evaluation
        can_accept = (
            active_projects_count < max_concurrent_projects
            and agent_availability_pct >= 30.0
            and human_availability_pct >= 20.0
        )

        bottleneck_reason = None
        if not can_accept:
            if active_projects_count >= max_concurrent_projects:
                bottleneck_reason = f"Max concurrent projects capacity reached ({active_projects_count}/{max_concurrent_projects})."
            elif agent_availability_pct < 30.0:
                bottleneck_reason = f"AI Agent pool utilization critical (Availability: {agent_availability_pct}%)."
            else:
                bottleneck_reason = f"Human expert availability low ({human_availability_pct}%)."

        state = ResourceWorkloadState(
            current_active_projects=active_projects_count,
            queue_depth=queue_depth,
            agent_availability_pct=agent_availability_pct,
            human_availability_pct=human_availability_pct,
            can_accept_new_work=can_accept,
            bottleneck_reason=bottleneck_reason
        )

        logger.debug(
            "Evaluated resource planner capacity",
            can_accept=can_accept,
            active=active_projects_count,
            queue=queue_depth,
            agent_avail=agent_availability_pct
        )
        return state


# Singleton Instance
resource_planner = CapabilityResourcePlanner()
