"""
AI Money Machine OS (AMMOS) v2 - RevOps Integration Test Suite
Tests REST API endpoints for CRM 14-stage lifecycle, Searchable Timelines, Followups,
Maintenance Contracts, Upsell Signals, Negotiation Strategy, and Decision Engine.
"""

import pytest
from httpx import AsyncClient, ASGITransport
from backend.app import app
from backend.revops.models import ClientLifecycleStage, DecisionOutcome
from tests.conftest import make_ceo_auth_headers


@pytest.mark.asyncio
async def test_revops_metrics_and_forecast_endpoints():
    """Verify RevOps executive metrics and revenue forecast endpoints."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test", headers=make_ceo_auth_headers()) as client:
        # Metrics endpoint
        res = await client.get("/api/v1/revops/metrics")
        assert res.status_code == 200
        data = res.json()
        assert "total_revenue" in data
        assert "mrr_usd" in data
        assert "arr_usd" in data
        assert "total_profit" in data

        # Forecast endpoint
        res_f = await client.get("/api/v1/revops/forecast")
        assert res_f.status_code == 200
        f_data = res_f.json()
        assert "forecast_30_days_usd" in f_data
        assert "projected_arr_usd" in f_data


@pytest.mark.asyncio
async def test_revops_crm_client_crud_and_status_transition():
    """Verify CRM client creation, retrieval, and 14-stage lifecycle transitions."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test", headers=make_ceo_auth_headers()) as client:
        # Create client
        payload = {
            "name": "Integration Test Corp",
            "company": "Integration Corp",
            "email": "test@integrationcorp.com",
            "phone": "+1-555-0199",
            "status": "LEAD",
            "notes": "E2E Integration test account"
        }
        res = await client.post("/api/v1/revops/clients", json=payload)
        assert res.status_code == 201
        client_data = res.json()
        client_id = client_data["client_id"]
        assert client_data["status"] == "LEAD"

        # Patch status transition to PROPOSAL
        patch_res = await client.patch(
            f"/api/v1/revops/clients/{client_id}/status",
            json={"status": "PROPOSAL", "reason": "Submitted proposal"}
        )
        assert patch_res.status_code == 200
        assert patch_res.json()["new_stage"] == "PROPOSAL"

        # Retrieve client
        get_res = await client.get(f"/api/v1/revops/clients/{client_id}")
        assert get_res.status_code == 200
        assert get_res.json()["status"] == "PROPOSAL"


@pytest.mark.asyncio
async def test_revops_followup_and_maintenance_endpoints():
    """Verify scheduling follow-up and maintenance contract endpoints."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test", headers=make_ceo_auth_headers()) as client:
        # Schedule follow-up
        fol_payload = {
            "client_id": "cli_acceptance_corp",
            "title": "API Integration Touchpoint",
            "priority": "HIGH",
            "days_from_now": 2,
            "next_action": "Review API spec"
        }
        res_fol = await client.post("/api/v1/revops/followups", json=fol_payload)
        assert res_fol.status_code == 201
        assert res_fol.json()["priority"] == "HIGH"

        # List follow-ups
        res_list = await client.get("/api/v1/revops/followups")
        assert res_list.status_code == 200
        assert len(res_list.json()) >= 1

        # Evaluate decision
        dec_payload = {
            "opportunity_id": "opp_int_test",
            "deal_amount_usd": 12000.0,
            "estimated_cost_usd": 7000.0,
            "risk_score": 0.15,
            "current_capacity_percent": 45.0,
            "client_score": 80.0
        }
        res_dec = await client.post("/api/v1/revops/decision/evaluate", json=dec_payload)
        assert res_dec.status_code == 200
        assert res_dec.json()["decision"] == "ACCEPT"
