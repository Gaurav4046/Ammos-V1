"""
AI Money Machine OS (AMMOS) v2 - Universal Project Decision Engine V2 Test Suite
Comprehensive unit tests verifying real-world project evaluations ($100 Logo, $400 Canva, $900 Dashboard, $250 Automation, $20k Enterprise, 3D CAD).
"""

import pytest
from backend.opportunity.capability_decomposer import (
    capability_decomposer,
    CapabilityAvailability
)
from backend.opportunity.universal_decision_engine import (
    universal_decision_engine,
    DecisionOutcome
)
from backend.core.master_brain import master_brain


def test_capability_decomposer_logo_design():
    """Test capability decomposition for a $100 Logo Design project."""
    res = capability_decomposer.decompose(
        title="Modern Minimalist Logo Design for Tech Startup",
        description="Need a clean, vector logo design for a tech company.",
        required_skills=["logo-design", "graphic-design"],
        category="DESIGN"
    )

    assert res.detected_domain == "DESIGN"
    assert res.overall_automation_pct >= 80.0
    assert res.total_human_hours <= 1.0
    assert res.total_internal_cost_usd < 30.0  # Far less than $100 budget
    assert res.capabilities_available_count >= 1


def test_universal_decision_engine_100_dollar_logo():
    """Test Universal Decision Engine V2 on $100 Logo Design (Must AUTO_ACCEPT)."""
    res = universal_decision_engine.evaluate_project(
        title="Minimalist Logo Design",
        stated_budget=100.0,
        description="Clean tech emblem",
        required_skills=["logo", "branding"],
        category="DESIGN"
    )

    assert res.decision == DecisionOutcome.AUTO_ACCEPT
    assert res.commercials.net_profit_usd > 50.0  # Profitable!
    assert res.commercials.profit_margin_pct >= 60.0
    assert res.overall_automation_pct >= 85.0
    assert res.requires_level4_ceo_gate is False


def test_universal_decision_engine_400_dollar_canva_templates():
    """Test Universal Decision Engine V2 on $400 Canva Social Media Templates."""
    res = universal_decision_engine.evaluate_project(
        title="Instagram & LinkedIn Canva Templates",
        stated_budget=400.0,
        description="Create 20 reusable social media post templates in Canva",
        required_skills=["canva", "banner", "graphics"],
        category="DESIGN"
    )

    assert res.decision == DecisionOutcome.AUTO_ACCEPT
    assert res.commercials.net_profit_usd >= 300.0
    assert res.overall_automation_pct >= 80.0


def test_universal_decision_engine_900_dollar_dashboard():
    """Test Universal Decision Engine V2 on $900 PowerBI / Dashboard Setup."""
    res = universal_decision_engine.evaluate_project(
        title="Executive Power BI Sales Dashboard",
        stated_budget=900.0,
        description="Connect SQL database to Power BI sales reporting dashboard",
        required_skills=["powerbi", "sql", "dashboard"],
        category="ANALYTICS"
    )

    assert res.decision == DecisionOutcome.AUTO_ACCEPT
    assert res.commercials.net_profit_usd >= 600.0
    assert res.overall_automation_pct >= 75.0


def test_universal_decision_engine_250_dollar_python_automation():
    """Test Universal Decision Engine V2 on $250 Python AI Automation Script."""
    res = universal_decision_engine.evaluate_project(
        title="Python Web Scraper & Lead Automation Bot",
        stated_budget=250.0,
        description="Scrape B2B lead directories and output clean CSV",
        required_skills=["python", "scraping", "bot"],
        category="PYTHON_AUTOMATION"
    )

    assert res.decision == DecisionOutcome.AUTO_ACCEPT
    assert res.commercials.net_profit_usd >= 180.0
    assert res.overall_automation_pct >= 85.0


def test_universal_decision_engine_20k_enterprise_portal():
    """Test Universal Decision Engine V2 on $20,000 Enterprise SaaS Portal (Triggers CEO Gate)."""
    res = universal_decision_engine.evaluate_project(
        title="Enterprise Customer SaaS Portal & Backend",
        stated_budget=20000.0,
        description="Full stack Next.js and FastAPI enterprise platform with SSO and Stripe",
        required_skills=["react", "fastapi", "python", "nextjs"],
        category="WEB_DEVELOPMENT"
    )

    assert res.decision == DecisionOutcome.AUTO_ACCEPT
    assert res.requires_level4_ceo_gate is True
    assert res.commercials.net_profit_usd >= 10000.0


def test_universal_decision_engine_3d_cad_build_capability():
    """Test Universal Decision Engine V2 on 3D CAD Architectural Project (Triggers BUILD_NEW_CAPABILITY or PARTNER)."""
    res = universal_decision_engine.evaluate_project(
        title="3D CAD Building Rendering",
        stated_budget=500.0,
        description="Create 3D CAD architectural model rendering",
        required_skills=["cad", "3d"],
        category="3D_GRAPHICS"
    )

    assert res.decision in [DecisionOutcome.BUILD_NEW_CAPABILITY, DecisionOutcome.PARTNER, DecisionOutcome.OUTSOURCE]


def test_master_brain_integration_v2():
    """Test MasterBrain DecisionCoordinator integration with Universal Engine V2."""
    res = master_brain.decision_coordinator.evaluate_project_acquisition(
        stated_budget=100.0,
        title="Logo Design Project",
        category="DESIGN"
    )

    assert res["decision"] == "ACCEPT"
    assert res["universal_decision_v2"] == "AUTO_ACCEPT"
    assert res["estimated_net_profit"] > 50.0
    assert res["automation_percentage"] >= 80.0
