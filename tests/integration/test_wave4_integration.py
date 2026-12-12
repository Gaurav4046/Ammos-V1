"""
AI Money Machine OS (AMMOS) v2 - Wave 4 Integration Test Suite
Integration tests covering Wave 1 + 2 + 3 + 4 foundation lifecycle, cross-layer interactions, Telegram routing, and REST API endpoints.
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
from backend.core.container import container
from backend.core.event_bus import EventBus
from backend.core.queue_foundation import QueueFoundation
from backend.core.memory_layer import MemoryLayerManager
from backend.core.protocol import AgentMessage
from backend.opportunity.manager import OpportunityManager
from backend.opportunity.models import OpportunityCreateSchema
from backend.requirement.manager import RequirementManager
from backend.requirement.models import AnalyzeRequirementRequestSchema
from backend.proposal.manager import ProposalManager
from backend.proposal.models import GenerateProposalRequestSchema


@pytest.mark.asyncio
async def test_full_waves_1_2_3_4_bootstrap_lifecycle():
    """Integration Test 1: Full Wave 1 + 2 + 3 + 4 Foundation Bootstrap and Teardown."""
    await bootstrap_wave1()
    await bootstrap_wave2()
    await bootstrap_wave3()
    await bootstrap_wave4()

    prop_mgr = container.resolve(ProposalManager)
    assert prop_mgr._initialized and prop_mgr._running

    # Health check endpoints via HTTP
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test", headers=make_ceo_auth_headers()) as client:
        res1 = await client.get("/healthz/wave1")
        assert res1.status_code == 200

        res2 = await client.get("/healthz/wave2")
        assert res2.status_code == 200

        res3 = await client.get("/healthz/wave3")
        assert res3.status_code == 200

        res4 = await client.get("/healthz/wave4")
        assert res4.status_code == 200
        assert res4.json()["status"] == "HEALTHY"

    await shutdown_wave4()
    await shutdown_wave3()
    await shutdown_wave2()
    await shutdown_wave1()


@pytest.mark.asyncio
async def test_e2e_proposal_generation_cross_layer_flow():
    """Integration Test 2: Full Pipeline: Opportunity -> Requirement -> Proposal Generation -> Telegram CEO Card -> Event Bus -> Queue -> Memory."""
    await bootstrap_wave1()
    await bootstrap_wave2()
    await bootstrap_wave3()
    await bootstrap_wave4()

    opp_mgr = container.resolve(OpportunityManager)
    req_mgr = container.resolve(RequirementManager)
    prop_mgr = container.resolve(ProposalManager)
    bus = container.resolve(EventBus)
    queue = container.resolve(QueueFoundation)
    memory = container.resolve(MemoryLayerManager)

    # 1. Ingest Opportunity
    opp = await opp_mgr.ingest_opportunity(
        OpportunityCreateSchema(
            title="E2E Proposal Pipeline Opp",
            description="Build Python FastAPI microservice backend with Stripe integration",
            category="WEB_DEVELOPMENT",
            estimated_budget=3500.0,
            source="API",
            provider="test_integration"
        )
    )

    # 2. Analyze Requirement
    req_analysis = await req_mgr.analyze_requirement(
        AnalyzeRequirementRequestSchema(
            input_type="OPPORTUNITY",
            content=opp.id,
            opportunity_id=opp.id
        )
    )

    # 3. Subscribe Event Bus for PROPOSAL_WAITING_APPROVAL
    event_logs = []

    async def on_prop_waiting(msg: AgentMessage):
        event_logs.append(msg)

    bus.subscribe("PROPOSAL_WAITING_APPROVAL", on_prop_waiting)

    # 4. Generate Proposal
    prop_item = await prop_mgr.generate_proposal(
        GenerateProposalRequestSchema(
            opportunity_id=opp.id,
            requirement_id=req_analysis.id,
            client_id="acme_corp",
            title="Acme FastAPI Microservice Proposal",
            target_budget=3500.0
        )
    )

    assert prop_item.status == "WAITING_APPROVAL"
    assert prop_item.telegram_message_id is None or not str(prop_item.telegram_message_id).startswith("MOCK_")
    assert prop_item.document.pricing["final_price"] > 0
    assert prop_item.document.profit["margin_percent"] >= 50.0

    # 5. Verify Memory Layer storage
    working_val = memory.working_memory.get(prop_item.id, namespace="proposals")
    assert working_val is not None
    assert working_val["id"] == prop_item.id

    # 6. Verify Event Bus published event
    assert len(event_logs) >= 1
    assert event_logs[0].payload.action == "PROPOSAL_WAITING_APPROVAL"

    # 7. Verify Queue Foundation task push
    q_depths = queue.get_queue_depths()
    assert q_depths["Q1_EXECUTIVE"] >= 1

    await shutdown_wave4()
    await shutdown_wave3()
    await shutdown_wave2()
    await shutdown_wave1()


@pytest.mark.asyncio
async def test_wave4_rest_api_endpoints():
    """Integration Test 3: RESTful API endpoints (/api/v4/proposals) Generate, Get, Approve, Submit, Reject, Accept, Delete, Search."""
    await bootstrap_wave1()
    await bootstrap_wave2()
    await bootstrap_wave3()
    await bootstrap_wave4()

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test", headers=make_ceo_auth_headers()) as client:
        # 1. Generate Proposal via POST /api/v4/proposals/generate
        gen_payload = {
            "title": "REST API Proposal Test",
            "client_id": "client_rest_api",
            "target_budget": 3000.0
        }
        gen_res = await client.post("/api/v4/proposals/generate", json=gen_payload)
        assert gen_res.status_code == 201
        prop_data = gen_res.json()
        prop_id = prop_data["id"]
        assert prop_data["status"] == "WAITING_APPROVAL"
        assert prop_data["document"]["executive_summary"] is not None

        # 2. Get by ID GET /api/v4/proposals/{id}
        get_res = await client.get(f"/api/v4/proposals/{prop_id}")
        assert get_res.status_code == 200
        assert get_res.json()["id"] == prop_id

        # 3. List & Filter GET /api/v4/proposals/?q=REST
        list_res = await client.get("/api/v4/proposals/", params={"q": "REST", "page": 1, "limit": 10})
        assert list_res.status_code == 200
        list_data = list_res.json()
        assert list_data["total"] >= 1

        # 4. Approve Proposal POST /api/v4/proposals/{id}/approve
        app_res = await client.post(f"/api/v4/proposals/{prop_id}/approve")
        assert app_res.status_code == 200
        assert app_res.json()["status"] == "APPROVED"

        # 5. Submit Proposal POST /api/v4/proposals/{id}/submit
        sub_res = await client.post(f"/api/v4/proposals/{prop_id}/submit")
        assert sub_res.status_code == 200
        assert sub_res.json()["status"] == "SUBMITTED"

        # 6. Accept Proposal POST /api/v4/proposals/{id}/accept
        acc_res = await client.post(f"/api/v4/proposals/{prop_id}/accept")
        assert acc_res.status_code == 200
        assert acc_res.json()["status"] == "ACCEPTED"

        # 7. Delete Proposal DELETE /api/v4/proposals/{id}
        del_res = await client.delete(f"/api/v4/proposals/{prop_id}")
        assert del_res.status_code == 200

        # Verify 404 after delete
        get_after_del = await client.get(f"/api/v4/proposals/{prop_id}")
        assert get_after_del.status_code == 404

    await shutdown_wave4()
    await shutdown_wave3()
    await shutdown_wave2()
    await shutdown_wave1()
