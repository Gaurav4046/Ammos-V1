"""
AI Money Machine OS (AMMOS) v2 - Knowledge & Asset Reuse Engine (KARE) Test Suite
Comprehensive unit tests covering KARE Asset Library, Similarity Engine, Auto-Reuse Recommender,
Memory Layer & Knowledge Graph Integration, and CEO Reuse Dashboard.
"""

import pytest
from backend.kare.models import (
    ReusableAsset,
    AssetCategoryEnum,
    ProjectAssetBundle
)
from backend.kare.asset_library import kare_asset_library
from backend.kare.similarity_engine import kare_similarity_engine
from backend.kare.auto_reuse import kare_auto_reuse_engine
from backend.kare.manager import kare_manager
from backend.opportunity.universal_decision_engine import universal_decision_engine


def test_asset_library_lookup_and_search():
    """Test KARE Asset Library search and lookup."""
    assets = kare_asset_library.get_all_assets()
    assert len(assets) >= 5

    # Search for "fastapi"
    search_res = kare_asset_library.search_assets(query="fastapi")
    assert len(search_res) >= 1
    assert "fastapi" in search_res[0].asset_name.lower() or "fastapi" in search_res[0].tags


def test_asset_library_reuse_recording():
    """Test recording asset reuse and metric accumulation."""
    updated = kare_asset_library.record_asset_reuse(
        asset_id="ast_prop_saas_01",
        revenue_usd=15000.0,
        profit_usd=13500.0,
        time_saved_hours=3.5
    )

    assert updated is not None
    assert updated.reuse_count >= 15
    assert updated.revenue_enabled_usd > 145000.0
    assert updated.profit_enabled_usd > 130500.0


def test_similarity_engine_search_and_savings():
    """Test KARE Similarity Engine search and savings calculation."""
    res = kare_similarity_engine.search_similar_intelligence(
        title="Enterprise FastAPI Next.js Portal",
        description="Build scalable FastAPI microservices with Next.js App Router and auth",
        required_skills=["fastapi", "nextjs", "python"],
        category="PROGRAMMING"
    )

    assert res.overall_similarity_score >= 70.0
    assert res.overall_reuse_score >= 60.0
    assert res.estimated_time_saved_hours >= 2.0
    assert res.estimated_cost_saved_usd >= 70.0
    assert len(res.top_matches) >= 1


def test_auto_reuse_recommendation_synthesis():
    """Test KARE Auto-Reuse Recommender turnkey asset package synthesis."""
    rec = kare_auto_reuse_engine.generate_recommendations(
        title="Minimalist Tech Logo & Branding Package",
        description="Create vector logo and brand identity guidelines",
        required_skills=["logo", "branding"],
        category="DESIGN"
    )

    assert rec.recommended_proposal_template_id is not None
    assert len(rec.recommended_prompt_ids) >= 1
    assert rec.estimated_turnaround_reduction_pct >= 40.0


def test_manager_project_bundle_ingestion_and_ceo_dashboard():
    """Test KAREManager project bundle ingestion and CEO Reuse Dashboard generation."""
    bundle = kare_manager.ingest_completed_project_bundle(
        project_id="prj_kare_unit_101",
        project_title="FastAPI Microservice SaaS Portal",
        domain="PROGRAMMING",
        stated_budget_usd=12000.0,
        actual_profit_usd=10800.0,
        time_taken_hours=14.0,
        required_capabilities=["PYTHON", "FASTAPI", "NEXT.JS"],
        assets={
            "PROPOSAL": "ast_prop_saas_01",
            "ARCHITECTURE": "ast_arch_fastapi_react_01",
            "CODE": "ast_code_auth_01"
        }
    )

    assert bundle.project_id == "prj_kare_unit_101"
    assert bundle.actual_profit_usd == 10800.0

    # CEO Reuse Dashboard
    dash = kare_manager.generate_ceo_reuse_dashboard()
    assert dash.total_reusable_assets >= 5
    assert dash.overall_hours_saved_total > 100.0
    assert len(dash.most_reused_assets) >= 1
    assert len(dash.highest_roi_assets) >= 1


def test_universal_decision_engine_kare_cost_savings_integration():
    """Test Universal Project Decision Engine integration with KARE cost savings."""
    decision_res = universal_decision_engine.evaluate_project(
        title="Enterprise FastAPI SaaS Portal",
        stated_budget=3500.0,
        description="FastAPI backend with React frontend",
        required_skills=["fastapi", "react", "python"],
        category="PROGRAMMING"
    )

    assert decision_res.decision.value == "AUTO_ACCEPT"
    assert decision_res.commercials.net_profit_usd > 3300.0  # High net profit due to KARE cost savings!
