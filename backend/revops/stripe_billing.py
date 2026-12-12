"""
AI Money Machine OS (AMMOS) v2 - Stripe Billing & Revenue Webhook Service
Handles Stripe Checkout session creation, Webhook signature verification, idempotency tracking,
and business state transitions (Proposal ACCEPTED, CRM Client WON / ACTIVE).
"""

from typing import Dict, Any, Optional, Set
import json
import threading
from datetime import datetime, timezone
import structlog
import stripe

from backend.config import settings
from backend.proposal.manager import proposal_manager
from backend.proposal.models import ProposalStatus
from backend.revops.crm import crm_manager
from backend.revops.models import ClientLifecycleStage

logger = structlog.get_logger("ammos.revops.stripe")


class StripeBillingService:
    """Enterprise Stripe Checkout & Webhook Integration Manager."""

    def __init__(self):
        self._processed_events: Set[str] = set()
        self._lock = threading.RLock()

    def is_stripe_configured(self) -> bool:
        """Check if Stripe secret key is configured with a live or test API key."""
        key = settings.STRIPE_SECRET_KEY
        return bool(key and not key.startswith("mock_") and not key.startswith("change-this"))

    def get_public_status(self) -> Dict[str, Any]:
        """
        Return public billing configuration status.
        SECRETS (STRIPE_SECRET_KEY, STRIPE_WEBHOOK_SECRET) ARE NEVER EXPOSED.
        """
        return {
            "connected": self.is_stripe_configured(),
            "publishable_key": settings.STRIPE_PUBLISHABLE_KEY if self.is_stripe_configured() else None,
            "webhook_configured": bool(settings.STRIPE_WEBHOOK_SECRET and not settings.STRIPE_WEBHOOK_SECRET.startswith("mock_")),
            "processed_events_count": len(self._processed_events)
        }

    def create_checkout_session(
        self,
        proposal_id: str,
        amount: Optional[float] = None,
        currency: str = "usd",
        client_email: Optional[str] = None,
        client_id: Optional[str] = None,
        custom_metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Create a Stripe Checkout session for an existing proposal.
        Returns Checkout Session details and URL.
        NOTE: Creating a checkout session DOES NOT mark the proposal as PAID.
        """
        proposal = proposal_manager.repository.get_by_id(proposal_id)
        if not proposal:
            raise ValueError(f"Proposal '{proposal_id}' not found.")

        # Determine price amount
        final_amount = amount
        if final_amount is None or final_amount <= 0:
            pricing = proposal.document.pricing or {}
            final_amount = float(pricing.get("final_price") or pricing.get("base_price") or 100.0)

        if final_amount <= 0:
            final_amount = 100.0

        unit_amount_cents = int(round(final_amount * 100))

        # Metadata to attach to Stripe Checkout session
        metadata = {
            "proposal_id": proposal_id,
            "client_id": client_id or proposal.client_id,
            "opportunity_id": proposal.opportunity_id or "",
            "requirement_id": proposal.requirement_id or ""
        }
        if custom_metadata:
            metadata.update(custom_metadata)

        # Real Stripe API Call if configured
        if self.is_stripe_configured():
            try:
                stripe.api_key = settings.STRIPE_SECRET_KEY
                session = stripe.checkout.Session.create(
                    payment_method_types=["card"],
                    line_items=[{
                        "price_data": {
                            "currency": currency.lower(),
                            "product_data": {
                                "name": proposal.title,
                                "description": f"AMMOS Services Proposal #{proposal_id}"
                            },
                            "unit_amount": unit_amount_cents,
                        },
                        "quantity": 1,
                    }],
                    mode="payment",
                    success_url=f"{settings.STRIPE_SUCCESS_URL}&session_id={{CHECKOUT_SESSION_ID}}",
                    cancel_url=settings.STRIPE_CANCEL_URL,
                    customer_email=client_email if client_email else None,
                    client_reference_id=proposal_id,
                    metadata=metadata
                )
                logger.info("Created real Stripe Checkout Session", session_id=session.id, proposal_id=proposal_id)
                return {
                    "session_id": session.id,
                    "checkout_url": session.url,
                    "amount": final_amount,
                    "currency": currency,
                    "proposal_id": proposal_id,
                    "livemode": session.livemode,
                    "status": "created"
                }
            except stripe.error.StripeError as err:
                logger.error("Stripe API error creating checkout session", error=str(err))
                raise ValueError(f"Stripe Checkout creation failed: {str(err)}")

        # Fallback for unconfigured environment: Production-ready simulated checkout response
        simulated_session_id = f"cs_simulated_{proposal_id}"
        simulated_url = f"https://checkout.stripe.com/pay/{simulated_session_id}"
        logger.info("Generated simulated Stripe Checkout URL (Stripe secret key not configured)", proposal_id=proposal_id)
        return {
            "session_id": simulated_session_id,
            "checkout_url": simulated_url,
            "amount": final_amount,
            "currency": currency,
            "proposal_id": proposal_id,
            "livemode": False,
            "status": "simulated_created",
            "notice": "Stripe API key not configured. Created production-ready checkout structure."
        }

    def verify_and_construct_event(self, payload_bytes: bytes, signature_header: str) -> Dict[str, Any]:
        """
        Cryptographically verify Stripe signature header against raw payload bytes using Stripe SDK HMAC verification.
        Always requires a valid STRIPE_WEBHOOK_SECRET; unsigned or tampered payloads are rejected.
        """
        if not signature_header:
            raise ValueError("Missing Stripe-Signature header.")

        webhook_secret = settings.STRIPE_WEBHOOK_SECRET
        if not webhook_secret or webhook_secret.startswith("mock_") or webhook_secret.startswith("replace-with"):
            raise ValueError("STRIPE_WEBHOOK_SECRET is not configured. Refusing unsigned webhook.")

        try:
            payload_str = payload_bytes.decode("utf-8")
            stripe.WebhookSignature.verify_header(
                payload_str,
                signature_header,
                webhook_secret,
                stripe.Webhook.DEFAULT_TOLERANCE,
            )
            return json.loads(payload_str)
        except (stripe.error.SignatureVerificationError, ValueError, json.JSONDecodeError) as err:
            logger.warning("Stripe Webhook signature verification failed", error=str(err))
            raise ValueError(f"Invalid Stripe webhook signature: {str(err)}")

    def handle_webhook_event(self, event_dict: Dict[str, Any]) -> Dict[str, Any]:
        """
        Idempotently process verified Stripe webhook events.
        Updates proposal to ACCEPTED and CRM Client to WON / ACTIVE on checkout.session.completed.
        """
        event_id = event_dict.get("id")
        if not event_id:
            event_id = f"evt_generated_{datetime.now(timezone.utc).timestamp()}"

        with self._lock:
            if event_id in self._processed_events:
                logger.info("Ignoring duplicate Stripe webhook event (Idempotent)", event_id=event_id)
                return {
                    "status": "already_processed",
                    "event_id": event_id,
                    "idempotent": True,
                    "message": "Event was previously processed."
                }

            event_type = event_dict.get("type", "")
            logger.info("Processing Stripe webhook event", event_id=event_id, event_type=event_type)

            if event_type == "checkout.session.completed":
                session = event_dict.get("data", {}).get("object", {})
                meta = session.get("metadata", {})
                
                proposal_id = meta.get("proposal_id") or session.get("client_reference_id")
                client_id = meta.get("client_id")
                
                raw_amount = session.get("amount_total")
                if raw_amount is None:
                    raw_amount = session.get("amount", 0)
                amount_paid = float(raw_amount) / 100.0 if raw_amount > 0 else 0.0

                proposal_updated = False
                if proposal_id:
                    prop = proposal_manager.repository.get_by_id(proposal_id)
                    if prop:
                        # 1. Update proposal status to ACCEPTED
                        proposal_manager.repository.update_status(proposal_id, ProposalStatus.ACCEPTED)
                        
                        # 2. Enrich proposal metadata with payment details
                        prop.metadata.update({
                            "stripe_checkout_session_id": session.get("id"),
                            "stripe_payment_status": "paid",
                            "stripe_amount_paid": amount_paid,
                            "stripe_currency": session.get("currency", "usd"),
                            "stripe_payment_intent": session.get("payment_intent"),
                            "paid_at": datetime.now(timezone.utc).isoformat()
                        })
                        if not client_id and prop.client_id:
                            client_id = prop.client_id
                        proposal_updated = True
                        logger.info("Proposal marked PAID & ACCEPTED via Stripe Webhook", proposal_id=proposal_id, amount=amount_paid)

                crm_updated = False
                if client_id:
                    # 3. Transition CRM client stage to WON / ACTIVE
                    crm_manager.update_status(
                        client_id=client_id,
                        new_status=ClientLifecycleStage.WON,
                        reason=f"Stripe Checkout payment of ${amount_paid:.2f} completed for proposal '{proposal_id}'"
                    )
                    crm_manager.update_revenue(client_id, amount_paid)
                    crm_manager.add_timeline_event(
                        client_id=client_id,
                        event_type="STRIPE_PAYMENT_RECEIVED",
                        details=f"Received payment of ${amount_paid:.2f} USD via Stripe Checkout session '{session.get('id')}'",
                        metadata={
                            "proposal_id": proposal_id,
                            "session_id": session.get("id"),
                            "amount": amount_paid
                        }
                    )
                    crm_updated = True

                self._processed_events.add(event_id)

                return {
                    "status": "success",
                    "event_id": event_id,
                    "event_type": event_type,
                    "proposal_id": proposal_id,
                    "proposal_updated": proposal_updated,
                    "client_id": client_id,
                    "crm_updated": crm_updated,
                    "amount_paid": amount_paid,
                    "action": "PROPOSAL_ACCEPTED_AND_CRM_WON"
                }

            # For unhandled event types, record event_id to maintain idempotency
            self._processed_events.add(event_id)
            return {
                "status": "ignored",
                "event_id": event_id,
                "event_type": event_type,
                "message": f"Event type '{event_type}' ignored."
            }

    def clear(self):
        """Clear idempotency state for test isolation."""
        with self._lock:
            self._processed_events.clear()


# Global Singleton Instance
stripe_billing_service = StripeBillingService()
