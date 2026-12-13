"""
YDB AI Agency OS — Module 6: Human Approval API Controller
Version: 1.0
Exposes endpoints for requesting and recording human approval decisions.
"""

import uuid
from typing import Optional, List
from fastapi import APIRouter, Depends, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from backend.database import get_db
from backend.services.human_approval_service import HumanApprovalService
from backend.middleware.authorization import require_permissions
from backend.permissions.roles import PermissionCode

agency_approval_api_router = APIRouter(prefix="/agency/approvals", tags=["Human Approval System"])


class RequestApprovalBody(BaseModel):
    approval_type: str
    entity_type: str
    entity_id: str
    summary: str
    proposed_price: float = 0.0
    proposed_timeline: str = "N/A"


class DecideApprovalBody(BaseModel):
    decision: str  # APPROVED, REJECTED, REVISED


@agency_approval_api_router.post(
    "/request",
    status_code=status.HTTP_201_CREATED,
    summary="Request Human Approval Gate (Telegram Notification)",
    dependencies=[Depends(require_permissions([PermissionCode.EXEC_OVERRIDE]))],
)
async def request_approval(body: RequestApprovalBody, db: AsyncSession = Depends(get_db)):
    """Request human approval for gated business action and send card to Telegram."""
    service = HumanApprovalService(db)
    approval = await service.request_human_approval(
        approval_type=body.approval_type,
        entity_type=body.entity_type,
        entity_id=body.entity_id,
        summary=body.summary,
        proposed_price=body.proposed_price,
        proposed_timeline=body.proposed_timeline,
    )
    return {
        "id": str(approval.id),
        "approval_type": approval.approval_type,
        "entity_type": approval.entity_type,
        "entity_id": approval.entity_id,
        "status": approval.status,
        "telegram_message_id": approval.telegram_message_id,
        "created_at": approval.created_at.isoformat() + "Z",
    }


@agency_approval_api_router.post(
    "/{approval_id}/decide",
    summary="Record Human Approval Decision",
    dependencies=[Depends(require_permissions([PermissionCode.EXEC_OVERRIDE]))],
)
async def decide_approval(approval_id: uuid.UUID, body: DecideApprovalBody, db: AsyncSession = Depends(get_db)):
    """Record human approval decision (APPROVED, REJECTED, REVISED)."""
    service = HumanApprovalService(db)
    approval = await service.record_human_decision(approval_id=approval_id, decision=body.decision)
    return {
        "id": str(approval.id),
        "status": approval.status,
        "updated_at": approval.updated_at.isoformat() + "Z",
    }


@agency_approval_api_router.get(
    "/pending",
    summary="Get Pending Human Approval Requests",
    dependencies=[Depends(require_permissions([PermissionCode.APPROVAL_READ]))],
)
async def get_pending_approvals(db: AsyncSession = Depends(get_db)):
    """Fetch list of all pending human approval requests."""
    service = HumanApprovalService(db)
    approvals = await service.get_pending_approvals()
    return [
        {
            "id": str(appr.id),
            "approval_type": appr.approval_type,
            "entity_type": appr.entity_type,
            "entity_id": appr.entity_id,
            "summary": appr.summary,
            "status": appr.status,
            "created_at": appr.created_at.isoformat() + "Z",
        }
        for appr in approvals
    ]
