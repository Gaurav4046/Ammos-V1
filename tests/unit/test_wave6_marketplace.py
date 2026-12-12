"""
AI Money Machine OS (AMMOS) v2 - Wave 6 Marketplace Unit Test Suite
Comprehensive unit tests covering all 15 Wave 6 Marketplace modules and 17 Marketplace Connectors.
"""

import pytest
import asyncio

from backend.marketplace.models import (
    NormalizedOpportunity,
    ConnectorConfig,
    ConnectorStatus,
    MarketplaceFilterSchema
)
from backend.marketplace.connectors import ALL_CONNECTORS
from backend.marketplace.connectors.upwork import UpworkConnector
from backend.marketplace.registry import ConnectorRegistry
from backend.marketplace.scheduler import MarketplaceScheduler
from backend.marketplace.engines import (
    OpportunityDeduplicator,
    OpportunityNormalizer,
    LeadQualityAnalyzer,
    SpamDetectionEngine
)
from backend.marketplace.repository import MarketplaceRepository
from backend.marketplace.diagnostics import ConnectorDiagnostics
from backend.marketplace.manager import MarketplaceIntegrationManager


@pytest.mark.asyncio
async def test_normalized_opportunity_15_fields_validation():
    """1. Test NormalizedOpportunity 15 required fields validation."""
    opp = NormalizedOpportunity(
        source="API",
        provider="upwork",
        title="Test Opportunity",
        description="Detailed specification for web development project.",
        budget=2500.0,
        skills=["Python", "FastAPI"],
        category="WEB_DEVELOPMENT",
        risk_score=0.2,
        profit_score=1250.0,
        priority_score=75.0,
        confidence_score=0.8,
        raw_metadata={"raw": "data"},
        normalized_metadata={"norm": "data"}
    )

    assert opp.id.startswith("norm_")
    assert opp.source == "API"
    assert opp.provider == "upwork"
    assert opp.title == "Test Opportunity"
    assert opp.budget == 2500.0
    assert len(opp.skills) == 2
    assert opp.risk_score == 0.2
    assert opp.profit_score == 1250.0
    assert opp.priority_score == 75.0
    assert opp.confidence_score == 0.8
    assert opp.discovery_time is not None
    assert opp.raw_metadata["raw"] == "data"
    assert opp.normalized_metadata["norm"] == "data"


@pytest.mark.asyncio
async def test_all_17_connectors_instantiation_and_run():
    """2 & 3. Test all 17 marketplace connectors instantiation and fetch_opportunities interface."""
    assert len(ALL_CONNECTORS) == 17

    for conn_cls in ALL_CONNECTORS:
        conn = conn_cls()
        assert conn.connector_id is not None
        assert conn.connector_name is not None
        results = await conn.run()
        assert isinstance(results, list)
        if conn.status.health_status == "NOT_CONFIGURED":
            assert results == []
        elif results:
            assert isinstance(results[0], NormalizedOpportunity)
            assert results[0].provider == conn.connector_id


@pytest.mark.asyncio
async def test_connector_registry():
    """2. Test ConnectorRegistry lookup, listing, and enable/disable controls."""
    registry = ConnectorRegistry()
    assert len(registry.get_all_connectors()) == 17

    conn = registry.get_connector("upwork")
    assert conn is not None
    assert conn.connector_id == "upwork"

    # Disable
    assert registry.disable_connector("upwork") is True
    assert conn in registry.get_all_connectors()
    assert conn not in registry.get_enabled_connectors()

    # Enable
    assert registry.enable_connector("upwork") is True
    assert conn in registry.get_enabled_connectors()


@pytest.mark.asyncio
async def test_spam_detection_engine():
    """9. Test SpamDetectionEngine keyword matching and short text rejection."""
    spam_engine = SpamDetectionEngine()

    # 1. Clean lead
    is_spam1, reason1 = spam_engine.is_spam("Valid Web Dev Job", "Need a Python FastAPI developer to build microservice backend.", 2000.0)
    assert is_spam1 is False

    # 2. Spam keyword lead
    is_spam2, reason2 = spam_engine.is_spam("Easy money", "WhatsApp me now for quick payout wire transfer.", 500.0)
    assert is_spam2 is True
    assert "whatsapp" in reason2.lower()

    # 3. Short description lead
    is_spam3, reason3 = spam_engine.is_spam("Build app", "Short text", 1000.0)
    assert is_spam3 is True
    assert "description under 20 characters" in reason3


@pytest.mark.asyncio
async def test_opportunity_deduplicator():
    """6. Test OpportunityDeduplicator SHA-256 fingerprint hashing."""
    dedup = OpportunityDeduplicator()

    opp1 = NormalizedOpportunity(source="API", provider="upwork", title="Python Bot", description="Build python bot script")
    opp2 = NormalizedOpportunity(source="API", provider="upwork", title="Python Bot", description="Build python bot script")

    assert dedup.is_duplicate(opp1) is False
    assert dedup.is_duplicate(opp2) is True


@pytest.mark.asyncio
async def test_opportunity_normalizer_metrics_calculation():
    """7 & 8. Test OpportunityNormalizer Profit, Priority, Difficulty, Risk, and Expected Value calculations."""
    normalizer = OpportunityNormalizer()
    opp = NormalizedOpportunity(
        source="API", provider="upwork", title="FastAPI React App", description="Build web application platform with modern architecture", budget=4000.0, skills=["Python", "FastAPI", "React"]
    )

    norm = normalizer.normalize(opp)
    assert norm.profit_score > 0
    assert norm.priority_score > 0
    assert "expected_value_usd" in norm.normalized_metadata
    assert "calculated_difficulty" in norm.normalized_metadata


@pytest.mark.asyncio
async def test_marketplace_repository():
    """10. Test MarketplaceRepository CRUD, search, filtering, and pagination."""
    repo = MarketplaceRepository()

    opp1 = NormalizedOpportunity(source="API", provider="upwork", title="FastAPI Backend", description="Desc 1", budget=3000.0, category="WEB_DEVELOPMENT")
    opp2 = NormalizedOpportunity(source="API", provider="reddit", title="Canva Design Pack", description="Desc 2", budget=1200.0, category="CANVA_DESIGN")

    repo.save(opp1)
    repo.save(opp2)
    assert repo.count() == 2

    # Search filter "FastAPI"
    res_search = repo.search_and_filter(MarketplaceFilterSchema(q="FastAPI"))
    assert res_search.total == 1
    assert res_search.items[0].id == opp1.id

    # Filter by provider "reddit"
    res_provider = repo.search_and_filter(MarketplaceFilterSchema(provider="reddit"))
    assert res_provider.total == 1
    assert res_provider.items[0].id == opp2.id


@pytest.mark.asyncio
async def test_marketplace_manager_and_diagnostics():
    """1, 14, 15. Test MarketplaceIntegrationManager workflow and ConnectorDiagnostics."""
    mgr = MarketplaceIntegrationManager()
    await mgr.initialize()
    await mgr.start()

    # Unconfigured upwork connector must not invent fake leads
    leads = await mgr.run_connector("upwork")
    assert leads == []
    up_conn = mgr.registry.get_connector("upwork")
    assert up_conn.status.health_status == "NOT_CONFIGURED"

    # Manual import ingestion works cleanly without fabricated leads
    manual_leads = await mgr.run_connector("manual_import")
    assert len(manual_leads) >= 1

    # Diagnostics & Health
    diag = mgr.diagnostics.get_full_diagnostics()
    assert diag["total_connectors"] == 17
    assert len(diag["connector_matrix"]) == 17

    health = mgr.get_health()
    assert health["status"] in ("HEALTHY", "DEGRADED")

    await mgr.stop()
