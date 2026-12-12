"""
AI Money Machine OS (AMMOS) v2 - Wave 2 Integration Test Suite
Integration tests covering Wave 1 + Wave 2 foundation lifecycle, cross-layer integrations, and RESTful API endpoints.
"""

import pytest
import asyncio
from httpx import AsyncClient, ASGITransport

from backend.app import app
from tests.conftest import make_ceo_auth_headers
from backend.core.wave1_init import bootstrap_wave1, shutdown_wave1
from backend.opportunity.init import bootstrap_wave2, shutdown_wave2
from backend.core.container import container
from backend.core.event_bus import EventBus
from backend.core.queue_foundation import QueueFoundation
from backend.core.memory_layer import MemoryLayerManager
from backend.core.protocol import AgentMessage
from backend.opportunity.manager import OpportunityManager
from backend.opportunity.models import OpportunityStatus


@pytest.mark.asyncio
async def test_wave1_and_wave2_bootstrap_lifecycle():
    """Integration Test 1: Full Wave 1 + Wave 2 Foundation Bootstrap and Teardown."""
    await bootstrap_wave1()
    await bootstrap_wave2()

    opp_mgr = container.resolve(OpportunityManager)
    assert opp_mgr._initialized and opp_mgr._running

    # Health overview check via HTTP
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test", headers=make_ceo_auth_headers()) as client:
        res1 = await client.get("/healthz/wave1")
        assert res1.status_code == 200
        assert res1.json()["overall_health"] in ("GREEN", "YELLOW")

        res2 = await client.get("/healthz/wave2")
        assert res2.status_code == 200
        assert res2.json()["status"] == "HEALTHY"

    await shutdown_wave2()
    await shutdown_wave1()


@pytest.mark.asyncio
async def test_e2e_opportunity_ingestion_and_wave1_cross_layer_flow():
    """Integration Test 2: Full Opportunity Ingestion -> Scoring -> Memory -> Event Bus -> Queue -> Master Brain."""
    await bootstrap_wave1()
    await bootstrap_wave2()

    opp_mgr = container.resolve(OpportunityManager)
    bus = container.resolve(EventBus)
    queue = container.resolve(QueueFoundation)
    memory = container.resolve(MemoryLayerManager)

    # 1. Subscribe event handler for OPPORTUNITY_SCORED
    event_logs = []

    async def on_opp_scored(msg: AgentMessage):
        event_logs.append(msg)

    bus.subscribe("OPPORTUNITY_SCORED", on_opp_scored)

    # 2. Trigger mock provider polling
    ingested_items = await opp_mgr.poll_providers()
    assert len(ingested_items) >= 4

    # 3. Verify Memory Layer storage
    first_item = ingested_items[0]
    working_val = memory.working_memory.get(first_item.id, namespace="opportunities")
    assert working_val is not None
    assert working_val["id"] == first_item.id

    lt_val = memory.long_term_memory.load_entity("opportunity", first_item.id)
    assert lt_val is not None

    # 4. Verify Event Bus published events
    assert len(event_logs) >= len(ingested_items)
    assert event_logs[0].payload.action == "OPPORTUNITY_SCORED"

    # 5. Verify Queue Foundation received tasks
    q_depths = queue.get_queue_depths()
    assert (q_depths["Q1_EXECUTIVE"] + q_depths["Q2_INGESTION"]) >= len(ingested_items)

    await shutdown_wave2()
    await shutdown_wave1()


@pytest.mark.asyncio
async def test_wave2_rest_api_endpoints():
    """Integration Test 3: RESTful API endpoints (/api/v2/opportunities) CRUD, search, filter, pagination, transition."""
    await bootstrap_wave1()
    await bootstrap_wave2()

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test", headers=make_ceo_auth_headers()) as client:
        # 1. Create opportunity via POST /api/v2/opportunities/
        payload = {
            "source": "API",
            "provider": "http_test",
            "title": "API Integration Test Web App",
            "description": "Full stack FastAPI & React Web Application development",
            "category": "WEB_DEVELOPMENT",
            "required_skills": ["python", "fastapi", "react"],
            "estimated_budget": 2800.0
        }
        create_res = await client.post("/api/v2/opportunities/", json=payload)
        assert create_res.status_code == 201
        opp_data = create_res.json()
        opp_id = opp_data["id"]
        assert opp_data["title"] == "API Integration Test Web App"
        assert opp_data["status"] == "SCORED"
        assert opp_data["priority_score"] > 0

        # 2. Get by ID GET /api/v2/opportunities/{id}
        get_res = await client.get(f"/api/v2/opportunities/{opp_id}")
        assert get_res.status_code == 200
        assert get_res.json()["id"] == opp_id

        # 3. List & Filter GET /api/v2/opportunities/?q=FastAPI
        list_res = await client.get("/api/v2/opportunities/", params={"q": "FastAPI", "page": 1, "limit": 10})
        assert list_res.status_code == 200
        list_data = list_res.json()
        assert list_data["total"] >= 1
        assert list_data["items"][0]["id"] == opp_id

        # 4. Update PUT /api/v2/opportunities/{id}
        update_payload = {"title": "Updated API Integration Title"}
        update_res = await client.put(f"/api/v2/opportunities/{opp_id}", json=update_payload)
        assert update_res.status_code == 200
        assert update_res.json()["title"] == "Updated API Integration Title"

        # 5. Transition Status POST /api/v2/opportunities/{id}/transition?new_status=APPROVED
        trans_res = await client.post(f"/api/v2/opportunities/{opp_id}/transition", params={"new_status": "APPROVED"})
        assert trans_res.status_code == 200
        assert trans_res.json()["status"] == "APPROVED"

        # 6. Delete DELETE /api/v2/opportunities/{id}
        del_res = await client.delete(f"/api/v2/opportunities/{opp_id}")
        assert del_res.status_code == 200

        # Verify 404 after delete
        get_after_del = await client.get(f"/api/v2/opportunities/{opp_id}")
        assert get_after_del.status_code == 404

    await shutdown_wave2()
    await shutdown_wave1()
