"""
AI Money Machine OS (AMMOS) v2 - Wave 1 Master Brain
Central Orchestrator, Goal Manager, Task Dispatcher, Decision Coordinator, and System Governor.
"""

from enum import Enum
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
import uuid
import structlog
from pydantic import BaseModel, Field

from backend.core.module_lifecycle import IModuleLifecycle
from backend.core.protocol import AgentMessage, MessagePriority, MessageType, MessagePayload
from backend.core.agent_registry import agent_registry, AgentStatus
from backend.core.event_bus import event_bus
from backend.core.queue_foundation import queue_foundation, QueuePriority, TaskPayload
from backend.core.memory_layer import memory_layer
from backend.core.config_v2 import wave1_settings

logger = structlog.get_logger("ammos.master_brain")


class GoalStatus(str, Enum):
    """Operational status indicator for registered systemic goals."""
    PENDING = "PENDING"
    IN_PROGRESS = "IN_PROGRESS"
    ACHIEVED = "ACHIEVED"
    FAILED = "FAILED"
    PAUSED = "PAUSED"


class SystemGoal(BaseModel):
    """Represents a high-level operational goal tracked by Master Brain."""
    goal_id: str = Field(default_factory=lambda: f"goal_{uuid.uuid4().hex[:10]}")
    title: str = Field(description="Goal title description")
    target_metric: str = Field(description="Metric being optimized (e.g. NET_REVENUE, CONVERSION_RATE)")
    target_value: float = Field(description="Target numerical value to achieve")
    current_value: float = Field(default=0.0, description="Current progress value")
    status: GoalStatus = Field(default=GoalStatus.PENDING)
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    updated_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class GoalManager:
    """Sub-component of Master Brain managing high-level systemic revenue and operational goals."""

    def __init__(self):
        self._goals: Dict[str, SystemGoal] = {}

    def register_goal(self, title: str, target_metric: str, target_value: float) -> SystemGoal:
        """Register a new operational goal."""
        goal = SystemGoal(title=title, target_metric=target_metric, target_value=target_value)
        self._goals[goal.goal_id] = goal
        logger.info("Master Brain registered operational goal", goal_id=goal.goal_id, title=title, target=target_value)
        return goal

    def update_goal_progress(self, goal_id: str, current_value: float) -> Optional[SystemGoal]:
        """Update progress towards a goal and check achievement condition."""
        if goal_id not in self._goals:
            return None
        goal = self._goals[goal_id]
        goal.current_value = current_value
        goal.updated_at = datetime.now(timezone.utc).isoformat()

        if current_value >= goal.target_value:
            goal.status = GoalStatus.ACHIEVED
            logger.info("Goal ACHIEVED!", goal_id=goal_id, title=goal.title, achieved_value=current_value)
        elif goal.status == GoalStatus.PENDING and current_value > 0:
            goal.status = GoalStatus.IN_PROGRESS

        return goal

    def get_goal(self, goal_id: str) -> Optional[SystemGoal]:
        return self._goals.get(goal_id)

    def get_all_goals(self) -> List[SystemGoal]:
        return list(self._goals.values())


class TaskDispatcher:
    """Sub-component of Master Brain evaluating task priority and routing to queues or capable agents."""

    def __init__(self):
        self._dispatched_count: int = 0

    async def dispatch_task(
        self,
        task_name: str,
        payload: Dict[str, Any],
        capability_required: Optional[str] = None,
        priority: QueuePriority = QueuePriority.Q3_EXECUTION,
        correlation_id: Optional[str] = None
    ) -> TaskPayload:
        """Dispatch a task to the appropriate priority queue after capability check."""
        corr_id = correlation_id or f"{wave1_settings.DEFAULT_CORRELATION_ID_PREFIX}{uuid.uuid4().hex[:8]}"

        if capability_required:
            capable_agents = agent_registry.find_agents_by_capability(capability_required)
            if not capable_agents:
                logger.warning(
                    "No active agent found for required capability, queuing task anyway",
                    capability=capability_required,
                    task_name=task_name
                )

        task = await queue_foundation.push_task(
            priority=priority,
            task_name=task_name,
            payload=payload,
            correlation_id=corr_id
        )

        self._dispatched_count += 1
        logger.info(
            "Task dispatched by Master Brain",
            task_id=task.task_id,
            task_name=task_name,
            priority=priority.value,
            correlation_id=corr_id
        )
        return task


class DecisionCoordinator:
    """Sub-component of Master Brain evaluating risk, pricing, scope ambiguity, and consensus gating."""

    def evaluate_project_acquisition(
        self,
        stated_budget: float,
        estimated_hours: float = 10.0,
        base_hourly_rate: float = 35.0,
        risk_factor: float = 0.20,
        ambiguity_score: float = 0.15,
        title: str = "Enterprise Automation Project",
        description: str = "",
        required_skills: Optional[List[str]] = None,
        category: str = "GENERAL"
    ) -> Dict[str, Any]:
        """Evaluate project financial viability and decision gate using Universal Project Decision Engine V2."""
        from backend.opportunity.universal_decision_engine import universal_decision_engine

        v2_result = universal_decision_engine.evaluate_project(
            title=title,
            stated_budget=stated_budget,
            description=description,
            required_skills=required_skills or [],
            category=category,
            human_hourly_rate=base_hourly_rate
        )

        capped_risk = min(risk_factor, wave1_settings.MAX_RISK_MULTIPLIER)
        estimated_cost = v2_result.commercials.internal_cost_usd
        desired_margin = 0.40  # 40% Net profit margin floor
        minimum_acceptable_price = round(estimated_cost / (1.0 - desired_margin), 2) if desired_margin < 1.0 else estimated_cost
        requires_consensus = stated_budget >= wave1_settings.HIGH_COST_THRESHOLD_USD

        # Decision Mapping for backward compatibility
        v2_decision_val = v2_result.decision.value
        if v2_decision_val in ["AUTO_ACCEPT", "BUILD_NEW_CAPABILITY"]:
            compat_decision = "ACCEPT"
        elif v2_decision_val in ["MANUAL_REVIEW", "OUTSOURCE", "PARTNER"]:
            compat_decision = "HUMAN_REVIEW"
        else:
            compat_decision = "REJECT"

        result = {
            "decision": compat_decision,
            "universal_decision_v2": v2_decision_val,
            "primary_reason": v2_result.primary_reason,
            "stated_budget": stated_budget,
            "estimated_cost": estimated_cost,
            "minimum_acceptable_price": minimum_acceptable_price,
            "estimated_net_profit": v2_result.commercials.net_profit_usd,
            "automation_percentage": v2_result.overall_automation_pct,
            "composite_ceo_growth_score": v2_result.commercials.composite_ceo_growth_score,
            "ambiguity_score": ambiguity_score,
            "risk_factor_used": capped_risk,
            "requires_2_agent_consensus": requires_consensus
        }

        logger.info(
            "Master Brain Decision Coordinator evaluated acquisition V2",
            decision=compat_decision,
            v2_decision=v2_decision_val,
            stated_budget=stated_budget,
            net_profit=result["estimated_net_profit"]
        )
        return result


class MasterBrain(IModuleLifecycle):
    """Central Master Brain orchestrating revenue goals, task dispatching, and decision coordination."""

    def __init__(self):
        self.goal_manager = GoalManager()
        self.task_dispatcher = TaskDispatcher()
        self.decision_coordinator = DecisionCoordinator()
        self._initialized: bool = False
        self._running: bool = False

    @property
    def module_name(self) -> str:
        return "MasterBrain"

    async def initialize(self) -> None:
        self._initialized = True
        logger.info("MasterBrain initialized")

    async def start(self) -> None:
        self._running = True
        logger.info("MasterBrain central orchestrator active")

    async def stop(self) -> None:
        self._running = False
        logger.info("MasterBrain stopped")

    def get_health(self) -> Dict[str, Any]:
        """Return MasterBrain health status and current operational metrics."""
        goals = self.goal_manager.get_all_goals()
        goals_summary = {
            "total_goals": len(goals),
            "achieved_goals": len([g for g in goals if g.status == GoalStatus.ACHIEVED]),
            "in_progress_goals": len([g for g in goals if g.status == GoalStatus.IN_PROGRESS])
        }

        return {
            "status": "HEALTHY" if self._initialized and self._running else "UNINITIALIZED",
            "brain_name": wave1_settings.BRAIN_NAME,
            "dispatched_tasks_count": self.task_dispatcher._dispatched_count,
            "goals_summary": goals_summary
        }


# Global MasterBrain Singleton
master_brain = MasterBrain()
