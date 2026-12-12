"""
YDB AI Agency OS — Module 9: Client Communication API Controller
Version: 1.0
Exposes endpoints for generating human client messages and Level 4 Telegram human approvals.
"""

import uuid
from typing import Optional
from fastapi import APIRouter, Depends, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from backend.database import get_db
from backend.services.client_comm_service import ClientCommService
from backend.middleware.authorization import require_permissions
from backend.permissions.roles import PermissionCode

comm_api_router = APIRouter(prefix="/agency/communication", tags=["Client Communication Intelligence"])


class GenerateCommRequest(BaseModel):
    message_type: str = "PROGRESS_UPDATE"
    context_notes: Optional[str] = None


@comm_api_router.post(
    "/{proposal_id}/generate",
    status_code=status.HTTP_201_CREATED,
    summary="Generate Human Client Message (Pending Telegram Approval)",
    dependencies=[Depends(require_permissions([PermissionCode.PRODUCT_CREATE]))],
)
async def generate_message(
    proposal_id: uuid.UUID,
    body: Optional[GenerateCommRequest] = None,
    db: AsyncSession = Depends(get_db),
):
    """Generate human client message (Reply, Follow-up, Progress, Delivery, Revision) and route to Telegram for Approval."""
    service = ClientCommService(db)
    m_type = body.message_type if body else "PROGRESS_UPDATE"
    notes = body.context_notes if body else None
    comm = await service.generate_client_message(proposal_id=proposal_id, message_type=m_type, context_notes=notes)
    return {
        "id": str(comm.id),
        "proposal_id": str(comm.proposal_id),
        "message_type": comm.message_type,
        "client_name": comm.client_name,
        "message_body": comm.message_body,
        "status": comm.status,
        "telegram_message_id": comm.telegram_message_id,
        "created_at": comm.created_at.isoformat() + "Z",
    }


@comm_api_router.post(
    "/{comm_id}/approve",
    summary="Human CEO Approval Gate for Client Message",
    dependencies=[Depends(require_permissions([PermissionCode.EXEC_OVERRIDE]))],
)
async def approve_message(comm_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    """Approve a client message for sending."""
    service = ClientCommService(db)
    comm = await service.approve_client_message(comm_id=comm_id)
    return {
        "id": str(comm.id),
        "status": comm.status,
        "approved_at": comm.updated_at.isoformat() + "Z",
    }
