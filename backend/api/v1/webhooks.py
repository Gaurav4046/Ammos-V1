"""
AI Money Machine OS (AMMOS) v2 - Public Webhooks Controller
Exposes unauthenticated public webhook receiver endpoints (e.g., Stripe, Telegram).
Strictly verifies Stripe Webhook signatures to ensure authentic payment notifications.
"""

from fastapi import APIRouter, Request, HTTPException, Header, status
import structlog

from backend.revops.stripe_billing import stripe_billing_service

webhooks_api_router = APIRouter(prefix="/webhooks", tags=["Webhooks & External Events"])
logger = structlog.get_logger("ammos.webhooks")


@webhooks_api_router.post("/stripe")
async def handle_stripe_webhook(
    request: Request,
    stripe_signature: str = Header(None, alias="Stripe-Signature")
):
    """
    Public Stripe Webhook Ingestion Endpoint.
    Does NOT require JWT bearer authentication (Stripe calls this endpoint directly).
    Mandatory requirement: Signature verification via Stripe-Signature header.
    Processes checkout.session.completed idempotently to mark proposals ACCEPTED and CRM Clients WON.
    """
    payload_bytes = await request.body()

    if not stripe_signature:
        logger.warning("Stripe webhook received without Stripe-Signature header")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Missing required Stripe-Signature header."
        )

    try:
        event = stripe_billing_service.verify_and_construct_event(payload_bytes, stripe_signature)
    except ValueError as err:
        logger.warning("Stripe Webhook signature error", error=str(err))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Webhook signature verification failed: {str(err)}"
        )
    except Exception as err:
        logger.error("Error processing Stripe webhook payload", error=str(err))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to parse webhook payload."
        )

    result = stripe_billing_service.handle_webhook_event(event)
    return result
