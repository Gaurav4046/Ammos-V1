"""
AI Money Machine OS (AMMOS) v2 - Universal Project Decision Engine V2
Evaluates ANY project from ANY source based on Capability Matrix, AI Automation %,
Internal Delivery Cost, Net Margin, and Strategic CEO Growth Value.
"""

from enum import Enum
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
import structlog

from backend.opportunity.capability_decomposer import (
    capability_decomposer,
    CapabilityDecompositionResult,
    CapabilityAvailability,
    CapabilityRequirement
)

logger = structlog.get_logger("ammos.universal_decision_engine")


class DecisionOutcome(str, Enum):
    """6 Decision Classifications for Universal Project Decision Engine V2."""
    AUTO_ACCEPT = "AUTO_ACCEPT"
    AUTO_REJECT = "AUTO_REJECT"
    MANUAL_REVIEW = "MANUAL_REVIEW"
    BUILD_NEW_CAPABILITY = "BUILD_NEW_CAPABILITY"
    OUTSOURCE = "OUTSOURCE"
    PARTNER = "PARTNER"


class CommercialAnalysis(BaseModel):
    """Step 5 Commercial & Strategic Financial Metrics."""
    revenue_usd: float
    internal_cost_usd: float
    net_profit_usd: float
    profit_margin_pct: float
    portfolio_value_score: float = Field(default=50.0, description="0 - 100 portfolio enhancement value")
    reputation_value_score: float = Field(default=50.0, description="0 - 100 review & client reputation value")
    template_reusability_score: float = Field(default=50.0, description="0 - 100 potential to turn into reusable AI workflow/agent")
    learning_value_score: float = Field(default=50.0, description="0 - 100 value of learning new domain capabilities")
    upsell_potential_score: float = Field(default=50.0, description="0 - 100 recurring retainer & upsell potential")
    composite_ceo_growth_score: float = Field(default=60.0, description="0 - 100 strategic composite value score")


class UniversalDecisionResult(BaseModel):
    """Complete Decision Output from Universal Decision Engine V2."""
    decision: DecisionOutcome
    primary_reason: str
    decision_explanation: str
    stated_budget_usd: float
    decomposition: CapabilityDecompositionResult
    commercials: CommercialAnalysis
    estimated_human_hours: float
    estimated_ai_hours: float
    overall_automation_pct: float
    delivery_turnaround_hours: float
    quality_assurance_target: float = Field(default=95.0, description="Target QA score (0-100)")
    expected_client_satisfaction: float = Field(default=98.0, description="Target client CSAT score (0-100)")
    requires_level4_ceo_gate: bool = Field(default=False, description="Whether CEO approval gate is mandatory")


class UniversalProjectDecisionEngine:
    """Core Universal Project Decision Engine V2."""

    def evaluate_project(
        self,
        title: str,
        stated_budget: float,
        description: str = "",
        required_skills: Optional[List[str]] = None,
        category: str = "GENERAL",
        source: str = "MANUAL",
        provider: str = "DIRECT",
        human_hourly_rate: float = 35.0
    ) -> UniversalDecisionResult:
        """Run 5-step Universal Decision Evaluation Pipeline on any project."""

        # STEP 1 & 2 & 3: Capability Decomposition & Availability Matrix Check
        decomp = capability_decomposer.decompose(
            title=title,
            description=description,
            required_skills=required_skills,
            category=category,
            human_hourly_rate=human_hourly_rate
        )

        # Integration: KARE Similarity Engine Asset Reuse Impact
        try:
            from backend.kare.similarity_engine import kare_similarity_engine
            kare_sim = kare_similarity_engine.search_similar_intelligence(
                title=title, description=description, required_skills=required_skills, category=category, human_hourly_rate=human_hourly_rate
            )
            kare_savings = kare_sim.estimated_cost_saved_usd
        except Exception:
            kare_savings = 0.0

        # STEP 4: Effort, Quality & Turnaround Estimation
        human_hrs = decomp.total_human_hours
        ai_hrs = decomp.total_ai_hours
        automation_pct = decomp.overall_automation_pct
        turnaround_hrs = max(1.0, human_hrs + ai_hrs)

        # STEP 5: Commercial & Strategic CEO Growth Analysis
        revenue = max(0.0, float(stated_budget))
        internal_cost = max(1.0, decomp.total_internal_cost_usd - kare_savings)
        net_profit = revenue - internal_cost
        profit_margin = round((net_profit / revenue) * 100.0, 2) if revenue > 0 else -100.0

        # Calculate Strategic CEO Growth Scores
        has_automation = "automation" in title.lower() or "bot" in title.lower() or "python" in title.lower()
        has_design = "logo" in title.lower() or "graphic" in title.lower() or "design" in title.lower()
        has_enterprise = revenue >= 5000.0

        portfolio_score = 90.0 if (has_enterprise or has_design) else (75.0 if has_automation else 60.0)
        reputation_score = 95.0 if revenue >= 100.0 else 70.0
        reusability_score = 95.0 if (has_automation or automation_pct >= 80.0) else 65.0
        learning_score = 85.0 if decomp.capabilities_missing_count > 0 else 50.0
        upsell_score = 90.0 if (has_enterprise or revenue >= 1000.0) else 65.0

        composite_ceo_score = round(
            (0.25 * portfolio_score) + (0.25 * reusability_score) + (0.20 * reputation_score) + (0.15 * upsell_score) + (0.15 * learning_score),
            2
        )

        commercials = CommercialAnalysis(
            revenue_usd=revenue,
            internal_cost_usd=internal_cost,
            net_profit_usd=round(net_profit, 2),
            profit_margin_pct=profit_margin,
            portfolio_value_score=portfolio_score,
            reputation_value_score=reputation_score,
            template_reusability_score=reusability_score,
            learning_value_score=learning_score,
            upsell_potential_score=upsell_score,
            composite_ceo_growth_score=composite_ceo_score
        )

        # STEP 6: DECISION SYNTHESIS RULE ENGINE

        # Check Level-4 CEO Gate threshold
        requires_ceo_gate = revenue >= 10000.0

        # Decision Logic:
        # Rule 1: High Budget Enterprise ($10,000+) -> MANUAL_REVIEW or AUTO_ACCEPT if all capabilities exist
        if requires_ceo_gate:
            if decomp.capabilities_missing_count == 0:
                decision = DecisionOutcome.AUTO_ACCEPT
                reason = f"High-Value Enterprise Deal (${revenue:,.2f}) with 100% Capabilities Available"
            else:
                decision = DecisionOutcome.MANUAL_REVIEW
                reason = f"High-Value Enterprise Deal (${revenue:,.2f}) requires Level-4 CEO Gate Review"

        # Rule 2: Missing Capability that can be built quickly (<= 2 hrs effort) & high reusability
        elif decomp.capabilities_missing_count > 0 and decomp.buildable_capabilities_count > 0:
            decision = DecisionOutcome.BUILD_NEW_CAPABILITY
            reason = f"Missing {decomp.capabilities_missing_count} capability, but buildable in <= 2 hrs (CEO Reusability Score: {reusability_score})"

        # Rule 3: Missing Capability that needs External Partner or Tool
        elif any(c.availability == CapabilityAvailability.PARTNER for c in decomp.capabilities):
            decision = DecisionOutcome.PARTNER
            reason = "Project requires external specialized strategic partner capability"

        elif any(c.availability == CapabilityAvailability.EXTERNAL_TOOL for c in decomp.capabilities):
            decision = DecisionOutcome.OUTSOURCE
            reason = "Project requires external tool or specialized contractor"

        # Rule 4: Profitable OR High Strategic Value (Even if low budget like $100 Logo!)
        elif (net_profit >= 5.0 and profit_margin >= 25.0) or (composite_ceo_score >= 70.0 and net_profit >= 0):
            decision = DecisionOutcome.AUTO_ACCEPT
            reason = f"Highly Profitable ({profit_margin:.1f}% Margin, ${net_profit:,.2f} Profit, {automation_pct}% AI Automated)"

        # Rule 5: Severe Loss & Zero Strategic Value -> AUTO_REJECT
        elif net_profit < 0 and composite_ceo_score < 45.0:
            decision = DecisionOutcome.AUTO_REJECT
            reason = f"Unprofitable (-${abs(net_profit):,.2f}) with low strategic CEO growth value"

        # Default Fallback: AUTO_ACCEPT if positive margin or manageable
        else:
            if net_profit >= 0:
                decision = DecisionOutcome.AUTO_ACCEPT
                reason = f"Positive Margin (${net_profit:,.2f}) with {automation_pct}% AI Automation"
            else:
                decision = DecisionOutcome.MANUAL_REVIEW
                reason = "Marginal profitability requires CEO review"

        explanation = (
            f"Project '{title}' evaluated across domain '{decomp.detected_domain}'. "
            f"AI Automation: {automation_pct}%. Revenue: ${revenue:,.2f}, Internal Cost: ${internal_cost:,.2f}, "
            f"Net Profit: ${net_profit:,.2f} ({profit_margin:.1f}% margin). "
            f"Strategic CEO Score: {composite_ceo_score}/100. Decision: {decision.value}."
        )

        result = UniversalDecisionResult(
            decision=decision,
            primary_reason=reason,
            decision_explanation=explanation,
            stated_budget_usd=revenue,
            decomposition=decomp,
            commercials=commercials,
            estimated_human_hours=human_hrs,
            estimated_ai_hours=ai_hrs,
            overall_automation_pct=automation_pct,
            delivery_turnaround_hours=turnaround_hrs,
            quality_assurance_target=95.0 if automation_pct >= 80.0 else 90.0,
            expected_client_satisfaction=98.0,
            requires_level4_ceo_gate=requires_ceo_gate
        )

        # Integration: Capability Intelligence Engine (CIE) Per-Project 12 Metrics Recording
        try:
            from backend.capability.manager import capability_intelligence_manager
            capability_intelligence_manager.record_project_metrics(
                project_id=f"eval_{title[:10]}_{revenue:.0f}",
                project_title=title,
                required_capabilities=[c.name for c in decomp.capabilities],
                capability_confidence=95.0 if decomp.capabilities_missing_count == 0 else 70.0,
                ai_automation_pct=automation_pct,
                human_effort_hours=human_hrs,
                delivery_time_hours=turnaround_hrs,
                profit_usd=round(net_profit, 2),
                portfolio_value_score=portfolio_score,
                review_value_score=reputation_score,
                learning_value_score=learning_score,
                recurring_revenue_value_score=upsell_score,
                demand_score=85.0,
                strategic_value_score=composite_ceo_score
            )
        except Exception as exc:
            logger.warning("CIE metrics recording warning", error=str(exc))

        logger.info(
            "Universal Decision Engine V2 evaluated project",
            title=title,
            decision=decision.value,
            budget=revenue,
            profit=net_profit,
            margin=profit_margin,
            automation_pct=automation_pct
        )
        return result


# Singleton Instance
universal_decision_engine = UniversalProjectDecisionEngine()
