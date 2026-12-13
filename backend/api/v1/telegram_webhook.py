"""
YDB AI Agency OS — Telegram Webhook API Controller
Version: 1.1
Exposes webhook receiver endpoint for Telegram inline button callbacks (including CDE: Approve, Reject, Review, Assign Human).
"""

import hmac
from typing import Optional, Dict, Any
from fastapi import APIRouter, Depends, status, Request, Header, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from backend.config import settings
from backend.database import get_db
from backend.integrations.telegram_bot import telegram_bot
from backend.middleware.authorization import require_permissions
from backend.permissions.roles import PermissionCode
from backend.services.human_approval_service import HumanApprovalService
from backend.services.capability_engine_service import CapabilityEngineService
from backend.logging import logger, get_correlation_id

telegram_api_router = APIRouter(prefix="/telegram", tags=["Telegram Command Center"])


def _verify_telegram_webhook_secret(
    x_telegram_bot_api_secret_token: Optional[str] = Header(None, alias="X-Telegram-Bot-Api-Secret-Token"),
) -> None:
    """Strictly verify Telegram secret token header to prevent spoofed webhook callbacks."""
    expected = settings.TELEGRAM_WEBHOOK_SECRET
    if not expected:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Telegram webhook secret is not configured.",
        )
    if not x_telegram_bot_api_secret_token or not hmac.compare_digest(x_telegram_bot_api_secret_token, expected):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Telegram webhook secret token.",
        )


class SendCardRequest(BaseModel):
    title: str
    summary: str
    entity_type: str
    entity_id: str
    proposed_price: float = 0.0
    proposed_timeline: str = "N/A"


@telegram_api_router.post(
    "/webhook",
    status_code=status.HTTP_200_OK,
    summary="Telegram Webhook Receiver for Inline Button Callbacks",
    dependencies=[Depends(_verify_telegram_webhook_secret)],
)
async def telegram_webhook(request: Request, db: AsyncSession = Depends(get_db)):
    """Receive Telegram Webhook updates and process inline button decisions."""
    data = await request.json()
    logger.info("Telegram Webhook payload received", data=data)

    if "callback_query" in data:
        callback = data["callback_query"]
        callback_data = callback.get("data", "")
        result = await telegram_bot.process_callback_query(callback_data)

        approval_id = result.get("approval_id")
        action = result.get("action", "")

        # Handle Capability Decision Engine (CDE) button callbacks
        if action in ["approve_cde", "reject_cde", "review_cde", "assign_human_cde"] and approval_id:
            cde_service = CapabilityEngineService(db)
            try:
                import uuid
                decision_map = {
                    "approve_cde": "APPROVE",
                    "reject_cde": "REJECT",
                    "review_cde": "REVIEW",
                    "assign_human_cde": "ASSIGN_HUMAN",
                }
                await cde_service.record_human_cde_decision(uuid.UUID(approval_id), decision_map[action])
            except Exception as exc:
                logger.warning("Could not automatically process CDE callback UUID", error=str(exc))

            return {"status": "ok", "processed_action": action, "type": "CDE_CALLBACK"}

        # Handle Standard Human Approval Callbacks
        if approval_id and action:
            service = HumanApprovalService(db)
            try:
                import uuid
                await service.record_human_decision(uuid.UUID(approval_id), action.upper())
            except Exception as exc:
                logger.warning("Could not automatically resolve approval UUID", error=str(exc))

        return {"status": "ok", "processed_action": action}

    return {"status": "ignored"}


class TestAlertRequest(BaseModel):
    event_type: str = "GATE_APPROVAL"
    title: str = "Test CEO Telegram Notification"
    message: str = "Level 4 Gate Approval required for $15,000 enterprise client proposal."
    metadata: Optional[Dict[str, Any]] = None


@telegram_api_router.post(
    "/send_card",
    status_code=status.HTTP_201_CREATED,
    summary="Dispatch Approval Card to Telegram Command Center",
    dependencies=[Depends(require_permissions([PermissionCode.APPROVAL_DECIDE]))],
)
async def send_card(body: SendCardRequest):
    """Dispatch an interactive task card with inline buttons to Telegram."""
    msg_id = await telegram_bot.send_interactive_card(
        title=body.title,
        summary=body.summary,
        entity_type=body.entity_type,
        entity_id=body.entity_id,
        proposed_price=body.proposed_price,
        proposed_timeline=body.proposed_timeline,
    )
    return {"message_id": msg_id, "status": "DISPATCHED"}


@telegram_api_router.get(
    "/status",
    status_code=status.HTTP_200_OK,
    summary="Check Non-Secret Telegram Command Center Configuration Status",
    dependencies=[Depends(require_permissions([PermissionCode.APPROVAL_DECIDE]))],
)
async def telegram_status():
    """Return Telegram configuration readiness without exposing tokens or secrets."""
    return telegram_bot.get_configuration_status()


@telegram_api_router.post(
    "/test-alert",
    status_code=status.HTTP_200_OK,
    summary="Dispatch Trigger Test Notification to Telegram",
    dependencies=[Depends(require_permissions([PermissionCode.APPROVAL_DECIDE]))],
)
async def test_alert(body: TestAlertRequest):
    """Trigger a test alert to CEO Telegram bot for any of the 9 notification types."""
    result = await telegram_bot.send_event_alert(
        event_type=body.event_type,
        title=body.title,
        message=body.message,
        metadata=body.metadata,
    )
    return result

