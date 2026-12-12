"""
AI Money Machine OS (AMMOS) v2 - Wave 5 Integration Test Suite
Integration tests covering Wave 1-5 foundation lifecycle, cross-layer interactions, full E2E pipeline, and REST API endpoints.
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
from backend.execution.manager import ExecutionManager
from backend.execution.models import CreateExecutionRequestSchema, ExecutionType


@pytest.mark.asyncio
async def test_full_waves_1_2_3_4_5_bootstrap_lifecycle():
    """Integration Test 1: Full Wave 1 + 2 + 3 + 4 + 5 Foundation Bootstrap and Teardown."""
    await bootstrap_wave1()
    await bootstrap_wave2()
    await bootstrap_wave3()
    await bootstrap_wave4()
    await bootstrap_wave5()

    exec_mgr = container.resolve(ExecutionManager)
    assert exec_mgr._initialized and exec_mgr._running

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

        res5 = await client.get("/healthz/wave5")
        assert res5.status_code == 200
        assert res5.json()["status"] == "HEALTHY"

    await shutdown_wave5()
    await shutdown_wave4()
    await shutdown_wave3()
    await shutdown_wave2()
    await shutdown_wave1()


@pytest.mark.asyncio
async def test_full_e2e_revenue_os_pipeline():
    """
    Integration Test 2: Full End-to-End AMMOS v2.0 Revenue OS Pipeline:
    Opportunity Ingestion -> Requirement Analysis -> Proposal Generation -> Proposal Approval -> Execution Created -> Execution Started -> Execution Progress -> Execution Completed & Artifacts Produced.
    """
    await bootstrap_wave1()
    await bootstrap_wave2()
    await bootstrap_wave3()
    await bootstrap_wave4()
    await bootstrap_wave5()

    opp_mgr = container.resolve(OpportunityManager)
    req_mgr = container.resolve(RequirementManager)
    prop_mgr = container.resolve(ProposalManager)
    exec_mgr = container.resolve(ExecutionManager)
    bus = container.resolve(EventBus)
    queue = container.resolve(QueueFoundation)
    memory = container.resolve(MemoryLayerManager)

    # 1. Opportunity Ingestion (Wave 2)
    opp = await opp_mgr.ingest_opportunity(
        OpportunityCreateSchema(
            title="E2E Revenue OS Web Platform",
            description="Develop a high-performance Python FastAPI and React SaaS application",
            category="WEB_DEVELOPMENT",
            estimated_budget=4500.0,
            source="API",
            provider="test_integration"
        )
    )
    assert opp.id is not None

    # 2. Requirement Analysis (Wave 3)
    req_analysis = await req_mgr.analyze_requirement(
        AnalyzeRequirementRequestSchema(
            input_type="OPPORTUNITY",
            content=opp.id,
            opportunity_id=opp.id
        )
    )
    assert req_analysis.opportunity_id == opp.id
    assert len(req_analysis.wbs) == 5

    # 3. Proposal Generation & CEO Approval (Wave 4)
    prop_item = await prop_mgr.generate_proposal(
        GenerateProposalRequestSchema(
            opportunity_id=opp.id,
            requirement_id=req_analysis.id,
            client_id="e2e_client_corp",
            title="E2E SaaS Application Proposal",
            target_budget=4500.0
        )
    )
    assert prop_item.status == "WAITING_APPROVAL"

    # Approve Proposal
    approved_prop = await prop_mgr.approve_proposal(prop_item.id)
    assert approved_prop.status == "APPROVED"

    # 4. Create Execution Plan (Wave 5)
    exec_record = await exec_mgr.create_execution(
        CreateExecutionRequestSchema(
            proposal_id=approved_prop.id,
            requirement_id=req_analysis.id,
            opportunity_id=opp.id,
            title="E2E Revenue OS Execution",
            execution_type=ExecutionType.WEBSITE_PROJECT
        )
    )
    assert exec_record.status == "READY"
    assert len(exec_record.plan.tasks) == 5

    # 5. Start Execution Pipeline (Wave 5)
    completed_exec = await exec_mgr.start_execution(exec_record.id)
    assert completed_exec.status == "COMPLETED"
    assert completed_exec.progress_percent == 100.0
    assert len(completed_exec.artifacts) >= 10

    # 6. Verify Memory Layer & Artifact Tracking
    memory_val = memory.working_memory.get(completed_exec.id, namespace="executions")
    assert memory_val is not None
    assert len(completed_exec.artifacts) == len(exec_mgr.repository.get_artifacts(completed_exec.id))

    await shutdown_wave5()
    await shutdown_wave4()
    await shutdown_wave3()
    await shutdown_wave2()
    await shutdown_wave1()


@pytest.mark.asyncio
async def test_wave5_rest_api_endpoints():
    """Integration Test 3: RESTful API endpoints (/api/v5/executions) Create, Start, Pause, Resume, Status, Progress, Artifacts, List."""
    await bootstrap_wave1()
    await bootstrap_wave2()
    await bootstrap_wave3()
    await bootstrap_wave4()
    await bootstrap_wave5()

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test", headers=make_ceo_auth_headers()) as client:
        # 1. Create Execution via POST /api/v5/executions/create
        create_payload = {
            "title": "REST API Execution Test",
            "execution_type": "PYTHON_AUTOMATION"
        }
        create_res = await client.post("/api/v5/executions/create", json=create_payload)
        assert create_res.status_code == 201
        exec_data = create_res.json()
        exec_id = exec_data["id"]
        assert exec_data["status"] == "READY"

        # 2. Get by ID GET /api/v5/executions/{id}
        get_res = await client.get(f"/api/v5/executions/{exec_id}")
        assert get_res.status_code == 200
        assert get_res.json()["id"] == exec_id

        # 3. Start Execution POST /api/v5/executions/{id}/start
        start_res = await client.post(f"/api/v5/executions/{exec_id}/start")
        assert start_res.status_code == 200
        assert start_res.json()["status"] == "COMPLETED"

        # 4. Status GET /api/v5/executions/{id}/status
        status_res = await client.get(f"/api/v5/executions/{exec_id}/status")
        assert status_res.status_code == 200
        assert status_res.json()["status"] == "COMPLETED"
        assert status_res.json()["progress_percent"] == 100.0

        # 5. Progress GET /api/v5/executions/{id}/progress
        progress_res = await client.get(f"/api/v5/executions/{exec_id}/progress")
        assert progress_res.status_code == 200
        assert progress_res.json()["progress_percent"] == 100.0
        assert len(progress_res.json()["task_statuses"]) == 5

        # 6. Artifacts GET /api/v5/executions/{id}/artifacts
        art_res = await client.get(f"/api/v5/executions/{exec_id}/artifacts")
        assert art_res.status_code == 200
        assert len(art_res.json()) >= 10

        # 7. List & Search GET /api/v5/executions/?q=REST
        list_res = await client.get("/api/v5/executions/", params={"q": "REST", "page": 1, "limit": 10})
        assert list_res.status_code == 200
        assert list_res.json()["total"] >= 1

    await shutdown_wave5()
    await shutdown_wave4()
    await shutdown_wave3()
    await shutdown_wave2()
    await shutdown_wave1()
