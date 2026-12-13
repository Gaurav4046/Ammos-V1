"""
AI Money Machine OS (AMMOS) v2 - Stripe Billing API Controller
Exposes protected billing endpoints for Stripe Checkout session creation and configuration status.
All endpoints require authenticated user/agent context. Secrets are NEVER returned in API responses.
"""

from typing import Dict, Any, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field

from backend.middleware.authentication import get_current_user_context
from backend.revops.stripe_billing import stripe_billing_service

billing_api_router = APIRouter(prefix="/billing", tags=["Stripe Billing & Revenue"])


class CreateCheckoutSessionRequest(BaseModel):
    proposal_id: str = Field(description="Target Proposal UUID")
    amount: Optional[float] = Field(default=None, description="Custom payment amount in USD (defaults to proposal final_price)")
    currency: str = Field(default="usd", description="3-letter currency code (e.g. usd, eur)")
    client_email: Optional[str] = Field(default=None, description="Client email for checkout session prefill")
    client_id: Optional[str] = Field(default=None, description="Associated CRM Client ID")
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Custom metadata key-value pairs")


class CheckoutSessionResponse(BaseModel):
    session_id: str
    checkout_url: str
    amount: float
    currency: str
    proposal_id: str
    status: str
    livemode: bool = False
    notice: Optional[str] = None


@billing_api_router.post("/checkout-session", response_model=CheckoutSessionResponse, status_code=status.HTTP_201_CREATED)
async def create_checkout_session(
    request_data: CreateCheckoutSessionRequest,
    user_ctx: dict = Depends(get_current_user_context)
):
    """
    Create a Stripe Checkout Session for an approved proposal.
    Requires authenticated JWT session (blocked in public demo mode).
    Creating a checkout session DOES NOT mark the proposal as PAID.
    """
    if user_ctx.get("is_demo_session"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Authenticated user session required for billing checkout operations.",
        )
    try:
        result = stripe_billing_service.create_checkout_session(
            proposal_id=request_data.proposal_id,
            amount=request_data.amount,
            currency=request_data.currency,
            client_email=request_data.client_email,
            client_id=request_data.client_id,
            custom_metadata=request_data.metadata
        )
        return CheckoutSessionResponse(**result)
    except ValueError as err:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(err)
        )
    except Exception as err:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal billing error: {str(err)}"
        )


@billing_api_router.get("/status")
async def get_billing_status(
    user_ctx: dict = Depends(get_current_user_context)
):
    """
    Return Stripe billing integration status.
    Requires authenticated user context. Secrets are strictly omitted.
    """
    return stripe_billing_service.get_public_status()
