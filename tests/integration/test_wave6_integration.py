"""
AI Money Machine OS (AMMOS) v2 - Wave 6 Integration Test Suite
Integration tests covering Wave 1-6 foundation lifecycle, connector pipeline, duplicate detection, stress, and REST API endpoints.
"""

import pytest
import asyncio
from httpx import AsyncClient, ASGITransport

from backend.app import app
from tests.conftest import make_ceo_auth_headers
from backend.core.wave1_init import bootstrap_wave1, shutdown_wave1
from backend.opportunity.init import bootstrap_wave2, shutdown_wave2
from backend.requirement.init import bootstrap_wave3, shutdown_wave3
from backend.proposal.init import bootstrap_wave4, shutdown_wave4
from backend.execution.init import bootstrap_wave5, shutdown_wave5
from backend.marketplace.init import bootstrap_wave6, shutdown_wave6

from backend.core.container import container
from backend.core.event_bus import EventBus
from backend.core.queue_foundation import QueueFoundation
from backend.core.memory_layer import MemoryLayerManager
from backend.core.protocol import AgentMessage

from backend.opportunity.manager import OpportunityManager
from backend.marketplace.manager import MarketplaceIntegrationManager
from backend.marketplace.models import NormalizedOpportunity, ManualImportRequestSchema


@pytest.mark.asyncio
async def test_full_waves_1_to_6_bootstrap_lifecycle():
    """Integration Test 1: Full Waves 1 to 6 Foundation Bootstrap and Teardown."""
    await bootstrap_wave1()
    await bootstrap_wave2()
    await bootstrap_wave3()
    await bootstrap_wave4()
    await bootstrap_wave5()
    await bootstrap_wave6()

    mkt_mgr = container.resolve(MarketplaceIntegrationManager)
    assert mkt_mgr._initialized and mkt_mgr._running

    # Health check endpoints via HTTP
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test", headers=make_ceo_auth_headers()) as client:
        res6 = await client.get("/healthz/wave6")
        assert res6.status_code == 200
        assert res6.json()["status"] == "HEALTHY"

    await shutdown_wave6()
    await shutdown_wave5()
    await shutdown_wave4()
    await shutdown_wave3()
    await shutdown_wave2()
    await shutdown_wave1()


@pytest.mark.asyncio
async def test_e2e_connector_to_opportunity_engine_flow():
    """
    Integration Test 2: Full Pipeline:
    Connector -> Normalized Opportunity -> Deduplication -> Spam Check -> Opportunity Engine -> Repository -> Queue -> Master Brain.
    """
    await bootstrap_wave1()
    await bootstrap_wave2()
    await bootstrap_wave3()
    await bootstrap_wave4()
    await bootstrap_wave5()
    await bootstrap_wave6()

    mkt_mgr = container.resolve(MarketplaceIntegrationManager)
    opp_mgr = container.resolve(OpportunityManager)
    bus = container.resolve(EventBus)
    queue = container.resolve(QueueFoundation)
    memory = container.resolve(MemoryLayerManager)

    # Subscribe Event Bus for MARKETPLACE_OPPORTUNITY_DISCOVERED
    event_logs = []

    async def on_mkt_discovered(msg: AgentMessage):
        event_logs.append(msg)

    bus.subscribe("MARKETPLACE_OPPORTUNITY_DISCOVERED", on_mkt_discovered)

    # 1. Verify unconfigured Upwork connector returns [] with NOT_CONFIGURED, and ingest submitted brief via manual_import
    upwork_leads = await mkt_mgr.run_connector("upwork")
    assert upwork_leads == []
    assert mkt_mgr.registry.get_connector("upwork").status.health_status == "NOT_CONFIGURED"
    discovered_leads = await mkt_mgr.run_connector("manual_import")
    assert len(discovered_leads) >= 1
    lead = discovered_leads[0]

    # 2. Verify lead normalized fields
    assert lead.profit_score > 0
    assert lead.priority_score > 0
    assert "expected_value_usd" in lead.normalized_metadata

    # 3. Verify Wave 2 Opportunity Engine repository received item
    opp_items = opp_mgr.repository.list_all()
    assert len(opp_items) >= 1
    assert any(o.title == lead.title for o in opp_items)

    # 4. Verify Memory Layer storage
    working_val = memory.working_memory.get(lead.id, namespace="marketplace_leads")
    assert working_val is not None
    assert working_val["id"] == lead.id

    # 5. Verify Event Bus published event
    assert len(event_logs) >= 1
    assert event_logs[0].payload.action == "MARKETPLACE_OPPORTUNITY_DISCOVERED"

    # 6. Verify Queue Foundation task push
    q_depths = queue.get_queue_depths()
    assert q_depths["Q2_INGESTION"] >= 1

    await shutdown_wave6()
    await shutdown_wave5()
    await shutdown_wave4()
    await shutdown_wave3()
    await shutdown_wave2()
    await shutdown_wave1()


@pytest.mark.asyncio
async def test_duplicate_detection_and_spam_rejection():
    """Integration Test 3: Duplicate Detection and Spam Filtering."""
    await bootstrap_wave1()
    await bootstrap_wave2()
    await bootstrap_wave3()
    await bootstrap_wave4()
    await bootstrap_wave5()
    await bootstrap_wave6()

    mkt_mgr = container.resolve(MarketplaceIntegrationManager)

    lead1 = NormalizedOpportunity(
        source="MANUAL", provider="test", title="Unique Integration Test Lead", description="Valid detailed requirements description text.", budget=2000.0
    )
    lead_spam = NormalizedOpportunity(
        source="MANUAL", provider="test", title="Spam Lead", description="WhatsApp me now for quick payout wire transfer.", budget=500.0
    )

    # First ingestion -> SUCCESS
    opp1 = await mkt_mgr.process_and_ingest_opportunity(lead1)
    assert opp1 is not None

    # Duplicate ingestion -> REJECTED (returns None)
    opp1_dup = await mkt_mgr.process_and_ingest_opportunity(lead1)
    assert opp1_dup is None

    # Spam ingestion -> REJECTED (returns None)
    opp_spam = await mkt_mgr.process_and_ingest_opportunity(lead_spam)
    assert opp_spam is None

    await shutdown_wave6()
    await shutdown_wave5()
    await shutdown_wave4()
    await shutdown_wave3()
    await shutdown_wave2()
    await shutdown_wave1()


@pytest.mark.asyncio
async def test_wave6_rest_api_endpoints():
    """Integration Test 4: RESTful API endpoints (/api/v6/marketplace) Run All, Run Single, Connector Status, Manual Import, Search, Health."""
    await bootstrap_wave1()
    await bootstrap_wave2()
    await bootstrap_wave3()
    await bootstrap_wave4()
    await bootstrap_wave5()
    await bootstrap_wave6()

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test", headers=make_ceo_auth_headers()) as client:
        # 1. Run All Connectors POST /api/v6/marketplace/connectors/run-all
        run_all_res = await client.post("/api/v6/marketplace/connectors/run-all")
        assert run_all_res.status_code == 200
        # Local non-mock connectors (manual_import, csv_import, website_scraper) yield >= 3 leads;
        # live RSS adds more when outbound network is available, while unconfigured marketplaces stay NOT_CONFIGURED.
        assert len(run_all_res.json()) >= 3

        # 2. Get Connector Statuses GET /api/v6/marketplace/connectors/status
        status_res = await client.get("/api/v6/marketplace/connectors/status")
        assert status_res.status_code == 200
        assert len(status_res.json()) == 17

        # 3. Manual Import POST /api/v6/marketplace/import/manual
        manual_payload = {
            "title": "REST API Manual Lead Import",
            "description": "Valid requirement description submitted via REST API.",
            "budget": 3500.0,
            "skills": ["Python", "FastAPI"]
        }
        manual_res = await client.post("/api/v6/marketplace/import/manual", json=manual_payload)
        assert manual_res.status_code == 201
        assert manual_res.json()["status"] == "SUCCESS"

        # 4. Search Opportunities GET /api/v6/marketplace/opportunities/search?q=REST
        search_res = await client.get("/api/v6/marketplace/opportunities/search", params={"q": "REST", "page": 1, "limit": 10})
        assert search_res.status_code == 200
        assert search_res.json()["total"] >= 1

        # 5. Connector Metrics GET /api/v6/marketplace/connectors/metrics
        metrics_res = await client.get("/api/v6/marketplace/connectors/metrics")
        assert metrics_res.status_code == 200
        assert metrics_res.json()["total_connectors"] == 17

    await shutdown_wave6()
    await shutdown_wave5()
    await shutdown_wave4()
    await shutdown_wave3()
    await shutdown_wave2()
    await shutdown_wave1()
