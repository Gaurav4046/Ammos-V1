"""
AI Money Machine OS (AMMOS) v2 - Client Acquisition Intelligence Unit Test Suite
Tests Market Intelligence, Client Psychology (15 Personas), Opportunity Scoring 2.0 (13 Dimensions),
Competitor Pricing, Outreach Intelligence, Proposal Psychology, Win Probability AI, Learning Loop, and Acquisition Service.
"""

import pytest
from backend.acquisition.models import ClientArchetype, OutreachChannel, CEOAcquisitionDecision
from backend.acquisition.market_intelligence import market_intelligence_engine
from backend.acquisition.client_psychology import client_psychology_engine
from backend.acquisition.opportunity_intelligence import opportunity_intelligence_v2_engine
from backend.acquisition.competitor_intelligence import competitor_intelligence_engine
from backend.acquisition.outreach_intelligence import outreach_intelligence_engine
from backend.acquisition.proposal_psychology import proposal_psychology_engine
from backend.acquisition.win_probability_ai import win_probability_ai_engine
from backend.acquisition.learning_loop import acquisition_learning_loop_engine
from backend.services.acquisition_service import acquisition_service


def setup_function():
    """Reset all acquisition stores before each unit test."""
    market_intelligence_engine.clear()
    client_psychology_engine.clear()
    opportunity_intelligence_v2_engine.clear()
    competitor_intelligence_engine.clear()
    outreach_intelligence_engine.clear()
    win_probability_ai_engine.clear()
    acquisition_learning_loop_engine.clear()


def test_market_intelligence_engine():
    """Verify market demand analytics and rate benchmarks."""
    report = market_intelligence_engine.analyze_category("Python FastAPI Microservices")
    assert report.demand_score >= 80.0
    assert report.rate_benchmark_hourly >= 75.0

    summary = market_intelligence_engine.get_market_trends_summary()
    assert len(summary["top_categories"]) >= 1
    assert summary["avg_hourly_rate_usd"] > 0.0


def test_client_psychology_persona_classification():
    """Verify classification across 15 client archetypes."""
    # Test Startup Founder
    p_startup = client_psychology_engine.analyze_client_psychology("cli_01", "TechSeed AI", "Co-Founder", "Fast MVP build")
    assert p_startup.persona_type == ClientArchetype.STARTUP_FOUNDER
    assert p_startup.communication_style == "DIRECT_ROI"

    # Test Enterprise Exec
    p_ent = client_psychology_engine.analyze_client_psychology("cli_02", "Global Corp Inc", "Director of IT", "SOC2 compliance needed")
    assert p_ent.persona_type == ClientArchetype.ENTERPRISE_EXECUTIVE
    assert p_ent.pricing_sensitivity == "PRICE_INSENSITIVE"

    # Test Agency Owner
    p_agency = client_psychology_engine.analyze_client_psychology("cli_03", "Digital Marketing Agency", "Managing Partner", "White label overflow")
    assert p_agency.persona_type == ClientArchetype.AGENCY_OWNER


def test_opportunity_intelligence_2_13_score_dimensions():
    """Verify 13 multi-dimensional opportunity scores & composite priority score."""
    score = opportunity_intelligence_v2_engine.evaluate_opportunity_v2(
        opportunity_id="opp_saas_100",
        budget_usd=10000.0,
        estimated_cost_usd=5000.0,
        tech_match_percent=95.0,
        competitor_count=2,
        client_rating=4.9,
        urgency_level="HIGH"
    )
    assert score.win_probability >= 0.70
    assert score.profit_score > 0.0
    assert score.final_priority_score >= 70.0
    assert "win_probability" in score.explanations
    assert "profit_score" in score.explanations


def test_competitor_pricing_analysis():
    """Verify competitor pricing estimation and recommended bid positioning."""
    prc = competitor_intelligence_engine.analyze_competitor_pricing(
        opportunity_id="opp_saas_100",
        client_budget_usd=6000.0,
        estimated_cost_usd=3000.0
    )
    assert prc.recommended_bid_usd > prc.min_profitable_bid_usd
    assert prc.recommended_bid_usd <= prc.max_acceptable_bid_usd
    assert prc.pricing_confidence > 0.80


def test_outreach_intelligence_channel_selection():
    """Verify automated channel selection and personalized outreach generation."""
    out_linkedin = outreach_intelligence_engine.generate_outreach_strategy(
        client_name="Alex Founder",
        company_name="Venture SaaS",
        project_topic="AI Customer Support Agent",
        persona=ClientArchetype.STARTUP_FOUNDER
    )
    assert out_linkedin.channel == OutreachChannel.LINKEDIN
    assert "Venture SaaS" in out_linkedin.subject

    out_whatsapp = outreach_intelligence_engine.generate_outreach_strategy(
        client_name="Dr. Smith",
        company_name="Smith Dental Clinic",
        project_topic="Patient Scheduling App",
        persona=ClientArchetype.LOCAL_BUSINESS
    )
    assert out_whatsapp.channel == OutreachChannel.WHATSAPP


def test_proposal_psychology_alignment():
    """Verify proposal tone, guarantees, and structure alignment."""
    config_ent = proposal_psychology_engine.build_proposal_config(
        persona=ClientArchetype.ENTERPRISE_EXECUTIVE,
        budget_usd=25000.0
    )
    assert config_ent.tone == "CONSERVATIVE_ENTERPRISE"
    assert any("SOC2" in g for g in config_ent.guarantees)


def test_win_probability_ai_prediction():
    """Verify win/negotiation/ghosting predictions and improvement suggestions."""
    pred = win_probability_ai_engine.predict_deal_outcomes(
        opportunity_id="opp_saas_100",
        win_prob_score=0.82,
        budget_usd=8000.0
    )
    assert pred.win_chance_percent == 82.0
    assert pred.rejection_chance_percent < 20.0
    assert len(pred.improvement_suggestions) >= 1


def test_acquisition_learning_loop():
    """Verify deal outcome logging and strategic recommendations."""
    log = acquisition_learning_loop_engine.record_outcome(
        deal_id="deal_win_01",
        outcome="WON",
        original_pricing_usd=10000.0,
        actual_pricing_usd=9500.0,
        notes="Client accepted quick 5% discount."
    )
    assert log.outcome == "WON"
    assert len(log.lessons_learned) >= 1
    assert len(log.strategic_recommendations) >= 1


def test_acquisition_service_end_to_end_plan():
    """Verify end-to-end acquisition evaluation and CEO decision."""
    res = acquisition_service.evaluate_and_plan_acquisition(
        opportunity_id="opp_e2e_01",
        client_name="Sarah CEO",
        company_name="HyperScale AI",
        project_topic="FastAPI Microservice Infrastructure",
        budget_usd=12000.0,
        estimated_cost_usd=6000.0,
        job_description="We need high-performance API backend."
    )
    assert res["ceo_decision"] in [d.value for d in CEOAcquisitionDecision]
    assert res["scores_v2"]["final_priority_score"] > 0.0
    assert res["outreach"]["subject"] != ""
