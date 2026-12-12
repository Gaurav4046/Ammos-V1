"""
YDB AI Agency OS — Module 4: Execution Intelligence API Controller
Version: 1.0
Exposes endpoints for generating and listing multi-domain project deliverables.
"""

import uuid
from typing import Optional, List
from fastapi import APIRouter, Depends, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from backend.database import get_db
from backend.services.execution_service import ExecutionService
from backend.middleware.authorization import require_permissions
from backend.permissions.roles import PermissionCode

execution_api_router = APIRouter(prefix="/agency/execution", tags=["Execution Intelligence"])


class GenerateDeliverablesRequest(BaseModel):
    deliverable_types: Optional[List[str]] = None


@execution_api_router.post(
    "/{proposal_id}/generate",
    status_code=status.HTTP_201_CREATED,
    summary="Generate Agency Deliverables (Web, Code, Docs, Graphics, Content)",
    dependencies=[Depends(require_permissions([PermissionCode.PRODUCT_CREATE]))],
)
async def generate_deliverables(
    proposal_id: uuid.UUID,
    body: Optional[GenerateDeliverablesRequest] = None,
    db: AsyncSession = Depends(get_db),
):
    """Automatically generate all required agency deliverables for an approved proposal."""
    service = ExecutionService(db)
    requested_types = body.deliverable_types if body else None
    deliverables = await service.generate_project_deliverables(proposal_id=proposal_id, requested_types=requested_types)
    return [
        {
            "id": str(d.id),
            "proposal_id": str(d.proposal_id),
            "deliverable_type": d.deliverable_type,
            "title": d.title,
            "quality_score": d.quality_score,
            "status": d.status,
            "file_path": d.file_path,
            "created_at": d.created_at.isoformat() + "Z",
        }
        for d in deliverables
    ]


@execution_api_router.get(
    "/{proposal_id}",
    summary="Get Deliverables by Proposal ID",
    dependencies=[Depends(require_permissions([PermissionCode.PRODUCT_READ]))],
)
async def get_deliverables(proposal_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    """Fetch list of generated deliverables for a proposal."""
    service = ExecutionService(db)
    deliverables = await service.get_deliverables_by_proposal_id(proposal_id=proposal_id)
    return [
        {
            "id": str(d.id),
            "proposal_id": str(d.proposal_id),
            "deliverable_type": d.deliverable_type,
            "title": d.title,
            "content_payload": d.content_payload,
            "quality_score": d.quality_score,
            "status": d.status,
        }
        for d in deliverables
    ]
