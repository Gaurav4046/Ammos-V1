"""
YDB AI Agency OS — Module 3: Proposal Intelligence API Controller
Version: 1.0
Exposes endpoints for generating human-like proposals and handling Level 4 Telegram human approvals.
"""

import uuid
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from backend.database import get_db
from backend.services.proposal_service import ProposalService
from backend.middleware.authorization import require_permissions
from backend.permissions.roles import PermissionCode

proposal_api_router = APIRouter(prefix="/agency/proposals", tags=["Proposal Intelligence"])


@proposal_api_router.post(
    "/{opportunity_id}/generate",
    status_code=status.HTTP_201_CREATED,
    summary="Generate Human-Like Proposal (Pending Telegram Approval)",
    dependencies=[Depends(require_permissions([PermissionCode.PRODUCT_CREATE]))],
)
async def generate_proposal(opportunity_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    """Generate a unique human-sounding proposal and route to Telegram for Level 4 CEO Approval."""
    service = ProposalService(db)
    proposal = await service.generate_proposal(opportunity_id=opportunity_id)
    return {
        "id": str(proposal.id),
        "opportunity_id": str(proposal.opportunity_id),
        "proposal_text": proposal.proposal_text,
        "proposed_price": proposal.proposed_price,
        "proposed_timeline": proposal.proposed_timeline,
        "status": proposal.status,
        "telegram_message_id": proposal.telegram_message_id,
        "created_at": proposal.created_at.isoformat() + "Z",
    }


@proposal_api_router.post(
    "/{proposal_id}/approve",
    summary="Human CEO Approval Gate for Client Proposal",
    dependencies=[Depends(require_permissions([PermissionCode.EXEC_OVERRIDE]))],
)
async def approve_proposal(proposal_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    """Approve a proposal for submission to client."""
    service = ProposalService(db)
    proposal = await service.approve_proposal(proposal_id=proposal_id)
    return {
        "id": str(proposal.id),
        "opportunity_id": str(proposal.opportunity_id),
        "status": proposal.status,
        "approved_at": proposal.updated_at.isoformat() + "Z",
    }
