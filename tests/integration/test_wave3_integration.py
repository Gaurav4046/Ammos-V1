"""
AI Money Machine OS (AMMOS) v2 - Wave 3 Integration Test Suite
Integration tests covering Wave 1 + 2 + 3 foundation lifecycle, cross-layer interactions, and RESTful API endpoints.
"""

import pytest
import asyncio
from httpx import AsyncClient, ASGITransport

from backend.app import app
from tests.conftest import make_ceo_auth_headers
from backend.core.wave1_init import bootstrap_wave1, shutdown_wave1
from backend.opportunity.init import bootstrap_wave2, shutdown_wave2
from backend.requirement.init import bootstrap_wave3, shutdown_wave3
from backend.core.container import container
from backend.core.event_bus import EventBus
from backend.core.queue_foundation import QueueFoundation
from backend.core.memory_layer import MemoryLayerManager
from backend.core.protocol import AgentMessage
from backend.opportunity.manager import OpportunityManager
from backend.opportunity.models import OpportunityCreateSchema
from backend.requirement.manager import RequirementManager
from backend.requirement.models import AnalyzeRequirementRequestSchema


@pytest.mark.asyncio
async def test_full_waves_1_2_3_bootstrap_lifecycle():
    """Integration Test 1: Full Wave 1 + Wave 2 + Wave 3 Foundation Bootstrap and Teardown."""
    await bootstrap_wave1()
    await bootstrap_wave2()
    await bootstrap_wave3()

    req_mgr = container.resolve(RequirementManager)
    assert req_mgr._initialized and req_mgr._running

    # Health check endpoints via HTTP
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test", headers=make_ceo_auth_headers()) as client:
        res1 = await client.get("/healthz/wave1")
        assert res1.status_code == 200

        res2 = await client.get("/healthz/wave2")
        assert res2.status_code == 200

        res3 = await client.get("/healthz/wave3")
        assert res3.status_code == 200
        assert res3.json()["status"] == "HEALTHY"

    await shutdown_wave3()
    await shutdown_wave2()
    await shutdown_wave1()


@pytest.mark.asyncio
async def test_e2e_requirement_analysis_cross_layer_flow():
    """Integration Test 2: Full Pipeline: Opportunity -> Requirement Analysis -> Memory -> Event Bus -> Queue -> Master Brain."""
    await bootstrap_wave1()
    await bootstrap_wave2()
    await bootstrap_wave3()

    opp_mgr = container.resolve(OpportunityManager)
    req_mgr = container.resolve(RequirementManager)
    bus = container.resolve(EventBus)
    queue = container.resolve(QueueFoundation)
    memory = container.resolve(MemoryLayerManager)

    # 1. Ingest an Opportunity first
    opp = await opp_mgr.ingest_opportunity(
        OpportunityCreateSchema(
            title="Cross Layer E2E Opportunity",
            description="Build Python FastAPI backend with Stripe payment processing",
            category="WEB_DEVELOPMENT",
            estimated_budget=3000.0,
            source="API",
            provider="test_integration"
        )
    )

    # 2. Subscribe Event Bus for REQUIREMENT_ANALYZED
    event_logs = []

    async def on_req_analyzed(msg: AgentMessage):
        event_logs.append(msg)

    bus.subscribe("REQUIREMENT_ANALYZED", on_req_analyzed)

    # 3. Analyze Requirement referencing Opportunity ID
    analysis = await req_mgr.analyze_requirement(
        AnalyzeRequirementRequestSchema(
            input_type="OPPORTUNITY",
            content=opp.id,
            opportunity_id=opp.id
        )
    )

    assert analysis.opportunity_id == opp.id
    assert analysis.status == "ANALYZED"
    assert len(analysis.wbs) == 5

    # 4. Verify Memory Layer storage
    working_val = memory.working_memory.get(analysis.id, namespace="requirements")
    assert working_val is not None
    assert working_val["id"] == analysis.id

    # 5. Verify Event Bus published event
    assert len(event_logs) >= 1
    assert event_logs[0].payload.action == "REQUIREMENT_ANALYZED"

    # 6. Verify Queue Foundation task push
    q_depths = queue.get_queue_depths()
    assert (q_depths["Q1_EXECUTIVE"] + q_depths["Q2_INGESTION"]) >= 1

    await shutdown_wave3()
    await shutdown_wave2()
    await shutdown_wave1()


@pytest.mark.asyncio
async def test_wave3_rest_api_endpoints():
    """Integration Test 3: RESTful API endpoints (/api/v3/requirements) Analyze, Get, Update, Delete, Re-analyze, List."""
    await bootstrap_wave1()
    await bootstrap_wave2()
    await bootstrap_wave3()

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test", headers=make_ceo_auth_headers()) as client:
        # 1. Analyze Requirement via POST /api/v3/requirements/analyze
        payload = {
            "input_type": "PLAIN_TEXT",
            "content": "Develop a responsive Next.js 14 dashboard frontend with TailwindCSS.",
            "title": "Next.js Dashboard Requirement",
            "budget_hint": 2200.0
        }
        analyze_res = await client.post("/api/v3/requirements/analyze", json=payload)
        assert analyze_res.status_code == 201
        req_data = analyze_res.json()
        req_id = req_data["id"]
        assert req_data["project_summary"] is not None
        assert req_data["status"] == "ANALYZED"

        # 2. Get by ID GET /api/v3/requirements/{id}
        get_res = await client.get(f"/api/v3/requirements/{req_id}")
        assert get_res.status_code == 200
        assert get_res.json()["id"] == req_id

        # 3. List & Filter GET /api/v3/requirements/?q=Next.js
        list_res = await client.get("/api/v3/requirements/", params={"q": "Next.js", "page": 1, "limit": 10})
        assert list_res.status_code == 200
        list_data = list_res.json()
        assert list_data["total"] >= 1
        assert list_data["items"][0]["id"] == req_id

        # 4. Update PUT /api/v3/requirements/{id}
        update_payload = {"risk_level": "MEDIUM", "recommended_execution_strategy": "MANUAL_REVIEW"}
        update_res = await client.put(f"/api/v3/requirements/{req_id}", json=update_payload)
        assert update_res.status_code == 200
        assert update_res.json()["risk_level"] == "MEDIUM"

        # 5. Re-analyze POST /api/v3/requirements/{id}/reanalyze
        re_res = await client.post(f"/api/v3/requirements/{req_id}/reanalyze")
        assert re_res.status_code == 200
        assert re_res.json()["status"] == "RE_ANALYZED"

        # 6. Delete DELETE /api/v3/requirements/{id}
        del_res = await client.delete(f"/api/v3/requirements/{req_id}")
        assert del_res.status_code == 200

        # Verify 404 after delete
        get_after_del = await client.get(f"/api/v3/requirements/{req_id}")
        assert get_after_del.status_code == 404

    await shutdown_wave3()
    await shutdown_wave2()
    await shutdown_wave1()
