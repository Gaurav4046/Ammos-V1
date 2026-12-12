"""
AI Money Machine OS (AMMOS) v2 - Autonomous Delivery Integration Test Suite
Tests REST API endpoints for CEO Delivery Dashboard, Project Orchestration, QA Audits, Artifacts,
Handover Packages, Change Requests, Bugs, and Deployment Preparation.
"""

import pytest
from httpx import AsyncClient, ASGITransport
from backend.app import app
from tests.conftest import make_ceo_auth_headers


@pytest.mark.asyncio
async def test_delivery_dashboard_endpoint():
    """Verify CEO Autonomous Delivery Center Dashboard endpoint."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test", headers=make_ceo_auth_headers()) as client:
        res = await client.get("/api/v1/delivery/dashboard")
        assert res.status_code == 200
        data = res.json()
        assert "running_projects" in data
        assert "qa_status_summary" in data
        assert "delivery_health_score" in data
        assert "recommended_master_brain_actions" in data


@pytest.mark.asyncio
async def test_delivery_project_creation_and_qa_audit_endpoints():
    """Verify delivery project creation, decomposition, and QA audit endpoints."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test", headers=make_ceo_auth_headers()) as client:
        # Create Project
        create_payload = {
            "project_name": "Acceptance Enterprise Portal",
            "project_type": "WEB_APP"
        }
        res_c = await client.post("/api/v1/delivery/projects", json=create_payload)
        assert res_c.status_code == 200
        prj_data = res_c.json()
        prj_id = prj_data["id"]

        # Decompose
        res_d = await client.post(f"/api/v1/delivery/projects/{prj_id}/decompose")
        assert res_d.status_code == 200
        wps = res_d.json()
        assert len(wps) >= 3

        # QA Audit
        qa_payload = {
            "code_quality_rating": 96.0,
            "architecture_rating": 95.0,
            "performance_rating": 94.0,
            "security_rating": 98.0,
            "doc_rating": 95.0
        }
        res_qa = await client.post(f"/api/v1/delivery/projects/{prj_id}/qa-audit", json=qa_payload)
        assert res_qa.status_code == 200
        qa_data = res_qa.json()
        assert qa_data["composite_qa_score"] >= 90.0


@pytest.mark.asyncio
async def test_delivery_handover_and_deployment_prep_endpoints():
    """Verify handover package generation and deployment preparation endpoints."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test", headers=make_ceo_auth_headers()) as client:
        prj_id = "prj_saas_portal_01"

        # Handover
        res_h = await client.post(f"/api/v1/delivery/projects/{prj_id}/handover")
        assert res_h.status_code == 200
        h_data = res_h.json()
        assert len(h_data["deliverables"]) >= 3

        # Deployment Prep
        res_dep = await client.post(f"/api/v1/delivery/projects/{prj_id}/deployment-prep?platform=VERCEL")
        assert res_dep.status_code == 200
        dep_data = res_dep.json()
        assert dep_data["free_option"]["cost_usd"] == 0.0
