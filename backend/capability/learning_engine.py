"""
AI Money Machine OS (AMMOS) v2 - Capability Learning Engine
Evaluates missing or low-confidence capabilities, estimates Learning Time, Learning Cost,
Expected Future Revenue, ROI %, Market Demand, Competition, and synthesizes 5 Core Actions:
(LEARN, IGNORE, PARTNER, BUY_TOOL, HIRE).
"""

from typing import Dict, Any, List, Optional
import structlog

from backend.capability.models import (
    LearningDecisionEnum,
    LearningRecommendation,
    CapabilityProfile
)
from backend.capability.capability_registry import capability_registry

logger = structlog.get_logger("ammos.capability.learning_engine")


class CapabilityLearningEngine:
    """Evaluates low-confidence capabilities and computes Learning ROI decisions."""

    def evaluate_learning_opportunity(
        self,
        capability_name: str,
        market_demand_score: float = 85.0,
        estimated_project_value_usd: float = 1500.0,
        competition_intensity_score: float = 50.0
    ) -> LearningRecommendation:
        """Run economic ROI evaluation for learning or acquiring a capability."""
        name_clean = capability_name.upper().replace(" ", "_").replace(".", "_")
        profile = capability_registry.get_profile(name_clean)

        current_confidence = profile.confidence_score if profile else 40.0

        # Estimate Learning Time & Cost
        if current_confidence < 40.0:
            learning_time_hours = 6.0  # Time required to build workflow & prompt template
            learning_cost_usd = 250.0   # API experiments + human setup cost
        elif current_confidence < 70.0:
            learning_time_hours = 3.0
            learning_cost_usd = 120.0
        else:
            learning_time_hours = 1.0
            learning_cost_usd = 40.0

        # Expected Future Revenue (Projected over next 6 months based on market demand)
        projected_deals_count = max(1, int(market_demand_score / 15.0))
        expected_future_revenue = projected_deals_count * estimated_project_value_usd

        # Calculate ROI %
        net_learning_profit = expected_future_revenue - learning_cost_usd
        roi_pct = round((net_learning_profit / learning_cost_usd) * 100.0, 1) if learning_cost_usd > 0 else 500.0

        # Synthesis Rule Engine:
        # Decision 1: Specialized Media Software Capability -> BUY_TOOL
        if ("VIDEO" in name_clean or "MEDIA" in name_clean) and current_confidence < 80.0:
            decision = LearningDecisionEnum.BUY_TOOL
            reason = f"Specialized media software capability (Confidence: {current_confidence}%). High ROI ({roi_pct:.1f}%) via external tool integration."
            action = f"Acquire SaaS tool API / plugin for '{capability_name}' ($49/mo)."

        # Decision 2: High Demand + High ROI + Low Learning Cost -> LEARN
        elif roi_pct >= 250.0 and learning_cost_usd <= 300.0 and market_demand_score >= 60.0:
            decision = LearningDecisionEnum.LEARN
            reason = f"High ROI ({roi_pct:.1f}%) and low learning cost (${learning_cost_usd:,.2f}). Rapid 2-3 hr workflow build."
            action = f"Build AI Workflow & Prompt Template for '{capability_name}' in <= {learning_time_hours:.1f} hrs."

        # Decision 3: Very High Complexity + Low Demand -> PARTNER
        elif market_demand_score < 40.0 and current_confidence < 50.0:
            decision = LearningDecisionEnum.PARTNER
            reason = f"Niche/low-demand capability (Demand: {market_demand_score}/100). Partner with specialist."
            action = f"Outsource '{capability_name}' to verified strategic partner."

        # Decision 4: Extreme Scale Enterprise Requirements -> HIRE
        elif estimated_project_value_usd >= 25000.0:
            decision = LearningDecisionEnum.HIRE
            reason = f"Large Enterprise contract (${estimated_project_value_usd:,.2f}). Hire dedicated senior specialist."
            action = f"Recruit dedicated senior expert for '{capability_name}'."

        # Decision 5: Low ROI + High Competition -> IGNORE
        elif roi_pct < 100.0 and competition_intensity_score >= 80.0:
            decision = LearningDecisionEnum.IGNORE
            reason = f"Oversaturated market with low ROI ({roi_pct:.1f}%). Focus on higher margin AI niches."
            action = f"Ignore '{capability_name}' market segment."

        else:
            decision = LearningDecisionEnum.LEARN
            reason = f"Positive ROI ({roi_pct:.1f}%) with manageable learning effort."
            action = f"Develop AI execution workflow for '{capability_name}'."

        rec = LearningRecommendation(
            capability_name=name_clean,
            decision=decision,
            primary_reason=reason,
            learning_time_hours=learning_time_hours,
            learning_cost_usd=learning_cost_usd,
            expected_future_revenue_usd=expected_future_revenue,
            estimated_roi_pct=roi_pct,
            market_demand_score=market_demand_score,
            competition_intensity_score=competition_intensity_score,
            recommended_action_summary=action
        )

        logger.info(
            "Capability Learning Engine evaluated opportunity",
            capability=name_clean,
            decision=decision.value,
            roi_pct=roi_pct,
            demand=market_demand_score
        )
        return rec


# Singleton Instance
learning_engine = CapabilityLearningEngine()
