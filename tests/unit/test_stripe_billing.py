"""
AI Money Machine OS (AMMOS) v2 - Stripe Billing & Webhooks Unit Test Suite
Verifies Stripe Checkout creation, signature verification, idempotency, business state transitions,
and secrecy of API keys.
"""

from typing import Dict, Any
import hashlib
import hmac
import json
import time
import pytest
from httpx import AsyncClient, ASGITransport
from jose import jwt

from backend.app import app
from backend.config import settings
from backend.proposal.manager import proposal_manager
from backend.proposal.models import ProposalItem, ProposalDocument, ProposalStatus
from backend.revops.crm import crm_manager
from backend.revops.models import ClientLifecycleStage
from backend.revops.stripe_billing import stripe_billing_service


@pytest.fixture(autouse=True)
def setup_test_environment(monkeypatch):
    """Reset repository and service states and configure cryptographic webhook test secret."""
    proposal_manager.repository.clear()
    crm_manager.clear()
    stripe_billing_service.clear()
    monkeypatch.setattr(settings, "STRIPE_WEBHOOK_SECRET", "whsec_test_unit_secret_key_for_hmac")


def sign_stripe_payload(payload_bytes: bytes, secret: str = "whsec_test_unit_secret_key_for_hmac") -> str:
    ts = str(int(time.time()))
    signed = f"{ts}.{payload_bytes.decode('utf-8')}".encode("utf-8")
    sig = hmac.new(secret.encode("utf-8"), signed, hashlib.sha256).hexdigest()
    return f"t={ts},v1={sig}"


def create_test_proposal(title: str = "Enterprise React App") -> ProposalItem:
    """Helper creating a test proposal in the proposal repository."""
    doc = ProposalDocument(
        executive_summary="Summary",
        client_understanding="Understanding",
        scope="Scope",
        deliverables=["React Dashboard"],
        timeline="2 weeks",
        pricing={"base_price": 5000.0, "final_price": 4500.0},
        profit={"estimated_cost": 1500.0, "estimated_profit": 3000.0, "margin_percent": 66.67},
        risk={"risk_level": "LOW", "risk_score": 0.1},
        call_to_action="Approve"
    )
    item = ProposalItem(
        title=title,
        client_id="cli_test_123",
        document=doc,
        status=ProposalStatus.APPROVED
    )
    proposal_manager.repository.save(item)
    return item


def get_jwt_headers(role: str = "CEO") -> Dict[str, str]:
    """Helper generating valid JWT Bearer token headers."""
    token = jwt.encode(
        {"sub": "test_user_id", "email": "test@ydb.ai", "role": role, "is_superuser": True},
        settings.SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM
    )
    return {"Authorization": f"Bearer {token}"}


@pytest.mark.asyncio
async def test_checkout_session_creation_without_live_stripe_payment():
    """Verify Stripe Checkout Session creation returns valid URL without requiring live Stripe key."""
    prop = create_test_proposal()

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        payload = {
            "proposal_id": prop.id,
            "currency": "usd",
            "client_email": "client@example.com"
        }
        resp = await client.post("/api/v1/billing/checkout-session", json=payload, headers=get_jwt_headers())
        assert resp.status_code == 201
        data = resp.json()
        assert "session_id" in data
        assert "checkout_url" in data
        assert data["proposal_id"] == prop.id
        assert data["amount"] == 4500.0

        # CRITICAL VERIFICATION: Creating checkout session MUST NOT mark proposal as ACCEPTED/PAID
        fetched_prop = proposal_manager.repository.get_by_id(prop.id)
        assert fetched_prop.status == ProposalStatus.APPROVED


@pytest.mark.asyncio
async def test_valid_signed_webhook_and_successful_payment_state_transition():
    """Verify webhook processes checkout.session.completed and transitions Proposal to ACCEPTED and CRM to WON."""
    prop = create_test_proposal()
    client_rec = crm_manager.create_client(
        name="Acme Corp Client",
        company="Acme Corp",
        email="acme@example.com",
        status=ClientLifecycleStage.PROPOSAL
    )
    # Link proposal to client
    prop.client_id = client_rec.client_id
    proposal_manager.repository.save(prop)

    webhook_payload = {
        "id": "evt_test_payment_001",
        "type": "checkout.session.completed",
        "data": {
            "object": {
                "id": "cs_test_session_001",
                "client_reference_id": prop.id,
                "amount_total": 450000,  # $4,500.00
                "currency": "usd",
                "payment_status": "paid",
                "metadata": {
                    "proposal_id": prop.id,
                    "client_id": client_rec.client_id
                }
            }
        }
    }

    raw_bytes = json.dumps(webhook_payload).encode("utf-8")
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.post(
            "/api/v1/webhooks/stripe",
            content=raw_bytes,
            headers={"Stripe-Signature": sign_stripe_payload(raw_bytes)}
        )
        assert resp.status_code == 200
        result = resp.json()
        assert result["status"] == "success"
        assert result["proposal_id"] == prop.id
        assert result["proposal_updated"] is True
        assert result["crm_updated"] is True
        assert result["amount_paid"] == 4500.0

    # Verify Proposal State Transition
    updated_prop = proposal_manager.repository.get_by_id(prop.id)
    assert updated_prop.status == ProposalStatus.ACCEPTED
    assert updated_prop.metadata.get("stripe_payment_status") == "paid"
    assert updated_prop.metadata.get("stripe_amount_paid") == 4500.0

    # Verify CRM Client State Transition
    updated_client = crm_manager.get_client(client_rec.client_id)
    assert updated_client.status == ClientLifecycleStage.WON
    assert updated_client.revenue == 4500.0


@pytest.mark.asyncio
async def test_invalid_signature_rejection():
    """Verify webhook rejects request missing Stripe-Signature header with HTTP 400."""
    webhook_payload = {"id": "evt_test_invalid", "type": "checkout.session.completed"}

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # Missing Stripe-Signature header
        resp = await client.post(
            "/api/v1/webhooks/stripe",
            content=json.dumps(webhook_payload).encode("utf-8")
        )
        assert resp.status_code == 400
        assert "Stripe-Signature" in resp.json()["detail"]


@pytest.mark.asyncio
async def test_duplicate_webhook_event_idempotency():
    """Verify duplicate webhook event IDs are processed idempotently without re-triggering transitions."""
    prop = create_test_proposal()

    webhook_payload = {
        "id": "evt_duplicate_001",
        "type": "checkout.session.completed",
        "data": {
            "object": {
                "id": "cs_test_duplicate",
                "amount_total": 200000,
                "metadata": {"proposal_id": prop.id}
            }
        }
    }

    raw_bytes = json.dumps(webhook_payload).encode("utf-8")
    headers = {"Stripe-Signature": sign_stripe_payload(raw_bytes)}
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # First processing
        resp1 = await client.post(
            "/api/v1/webhooks/stripe",
            content=raw_bytes,
            headers=headers
        )
        assert resp1.status_code == 200
        assert resp1.json()["status"] == "success"

        # Second processing (Duplicate Event)
        resp2 = await client.post(
            "/api/v1/webhooks/stripe",
            content=raw_bytes,
            headers=headers
        )
        assert resp2.status_code == 200
        result2 = resp2.json()
        assert result2["status"] == "already_processed"
        assert result2["idempotent"] is True


@pytest.mark.asyncio
async def test_unknown_proposal_reference_handled_safely():
    """Verify webhook handles nonexistent proposal_id gracefully without throwing unhandled exceptions."""
    webhook_payload = {
        "id": "evt_unknown_prop_001",
        "type": "checkout.session.completed",
        "data": {
            "object": {
                "id": "cs_test_unknown",
                "amount_total": 100000,
                "metadata": {"proposal_id": "nonexistent_proposal_999"}
            }
        }
    }

    raw_bytes = json.dumps(webhook_payload).encode("utf-8")
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.post(
            "/api/v1/webhooks/stripe",
            content=raw_bytes,
            headers={"Stripe-Signature": sign_stripe_payload(raw_bytes)}
        )
        assert resp.status_code == 200
        result = resp.json()
        assert result["status"] == "success"
        assert result["proposal_updated"] is False


@pytest.mark.asyncio
async def test_secrets_never_returned_in_api_responses():
    """Verify API responses strictly omit secret keys."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/api/v1/billing/status", headers=get_jwt_headers())
        assert resp.status_code == 200
        data = resp.json()
        raw_text = resp.text.lower()
        
        # Verify secret keys are NOT exposed
        assert "secret" not in data
        assert "sk_live" not in raw_text
        assert "sk_test" not in raw_text
        assert "whsec_" not in raw_text
