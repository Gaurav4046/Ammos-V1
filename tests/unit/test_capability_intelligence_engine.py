"""
AI Money Machine OS (AMMOS) v2 - Capability Intelligence Engine (CIE) Test Suite
Comprehensive unit tests covering Capability Registry, Learning Engine, Market Intelligence,
Resource Planner, Manager per-project 12 metrics tracking, and CEO Dashboard aggregations.
"""

import pytest
from backend.capability.models import (
    CapabilityProfile,
    LearningStatusEnum,
    LearningDecisionEnum
)
from backend.capability.capability_registry import capability_registry
from backend.capability.learning_engine import learning_engine
from backend.capability.market_intelligence import market_intelligence_engine
from backend.capability.resource_planner import resource_planner
from backend.capability.manager import capability_intelligence_manager


def test_capability_registry_lookup_and_profiles():
    """Test CapabilityRegistry profile fetching and initial profiles."""
    python_profile = capability_registry.get_profile("PYTHON")
    assert python_profile is not None
    assert python_profile.capability_name == "PYTHON"
    assert python_profile.confidence_score >= 90.0
    assert python_profile.projects_completed >= 10
    assert python_profile.templates_available_count >= 5


def test_capability_registry_feedback_loop_evolution():
    """Test capability score evolution upon project completion."""
    profile = capability_registry.record_project_completion(
        capability_name="PYTHON",
        revenue_usd=2500.0,
        profit_usd=2250.0,
        client_rating=5.0,
        templates_added=2,
        prompts_added=4
    )

    assert profile.projects_completed >= 19
    assert profile.revenue_generated_usd > 34500.0
    assert profile.profit_generated_usd > 31200.0
    assert profile.confidence_score >= 92.0


def test_learning_engine_decisions():
    """Test Learning Engine decisions (LEARN, BUY_TOOL, PARTNER, IGNORE)."""
    # 1. High ROI & Demand -> LEARN
    rec_learn = learning_engine.evaluate_learning_opportunity(
        capability_name="NEXT.JS",
        market_demand_score=90.0,
        estimated_project_value_usd=2500.0
    )
    assert rec_learn.decision in [LearningDecisionEnum.LEARN, LearningDecisionEnum.BUY_TOOL]
    assert rec_learn.estimated_roi_pct > 200.0

    # 2. Specialized Media Skill -> BUY_TOOL
    rec_tool = learning_engine.evaluate_learning_opportunity(
        capability_name="VIDEO_EDITING",
        market_demand_score=75.0
    )
    assert rec_tool.decision == LearningDecisionEnum.BUY_TOOL

    # 3. Niche / Low Demand -> PARTNER
    rec_partner = learning_engine.evaluate_learning_opportunity(
        capability_name="CAD_DRAFTING",
        market_demand_score=20.0
    )
    assert rec_partner.decision == LearningDecisionEnum.PARTNER


def test_market_intelligence_trends():
    """Test Market Intelligence trend classifications."""
    summary = market_intelligence_engine.analyze_market_trends()
    assert len(summary.high_demand_skills) >= 1
    assert len(summary.high_profit_niches) >= 1
    assert "DECLINING" in [t.trend_type for t in summary.skill_trends]


def test_resource_planner_capacity():
    """Test Resource Planner capacity checks."""
    state = resource_planner.evaluate_resource_capacity(
        estimated_delivery_hours=4.0,
        active_projects_count=2,
        agent_availability_pct=95.0,
        human_availability_pct=85.0
    )

    assert state.can_accept_new_work is True
    assert state.queue_depth == 1

    # Over capacity test
    over_state = resource_planner.evaluate_resource_capacity(
        active_projects_count=15,
        max_concurrent_projects=10
    )
    assert over_state.can_accept_new_work is False
    assert over_state.bottleneck_reason is not None


def test_manager_per_project_12_metrics_and_ceo_dashboard():
    """Test Manager 12 per-project metrics storage and CEO Dashboard generation."""
    record = capability_intelligence_manager.record_project_metrics(
        project_id="proj_unit_test_101",
        project_title="Unit Test AI Automation",
        required_capabilities=["PYTHON", "FASTAPI"],
        capability_confidence=95.0,
        ai_automation_pct=90.0,
        human_effort_hours=0.5,
        delivery_time_hours=1.5,
        profit_usd=1450.0,
        portfolio_value_score=85.0,
        review_value_score=95.0,
        learning_value_score=70.0,
        recurring_revenue_value_score=80.0,
        demand_score=90.0,
        strategic_value_score=88.0
    )

    assert record.project_id == "proj_unit_test_101"
    assert record.profit_usd == 1450.0

    # CEO Dashboard
    dash = capability_intelligence_manager.generate_ceo_dashboard()
    assert len(dash.top_skills) >= 1
    assert dash.avg_automation_pct > 70.0
    assert dash.total_templates_available >= 10
