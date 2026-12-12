"""
YDB AI Agency OS — Module 5: Quality Intelligence API Controller
Version: 1.0
Exposes endpoints for automated pre-delivery quality audits and auto-improvement logs.
"""

import uuid
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from backend.database import get_db
from backend.services.agency_qa_service import AgencyQAService
from backend.middleware.authorization import require_permissions
from backend.permissions.roles import PermissionCode

quality_api_router = APIRouter(prefix="/agency/quality", tags=["Quality Intelligence"])


@quality_api_router.post(
    "/{deliverable_id}/audit",
    status_code=status.HTTP_201_CREATED,
    summary="Run Pre-Delivery QA Audit (10 Dimensions & Auto-Improvement)",
    dependencies=[Depends(require_permissions([PermissionCode.RESEARCH_SUBMIT]))],
)
async def audit_deliverable(deliverable_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    """Perform automated pre-delivery QA review across 10 dimensions and auto-improve if Score < 75.0."""
    service = AgencyQAService(db)
    review = await service.audit_and_improve_deliverable(deliverable_id=deliverable_id)
    return {
        "id": str(review.id),
        "deliverable_id": str(review.deliverable_id),
        "grammar_score": review.grammar_score,
        "design_score": review.design_score,
        "performance_score": review.performance_score,
        "seo_score": review.seo_score,
        "brand_score": review.brand_score,
        "security_score": review.security_score,
        "logic_score": review.logic_score,
        "overall_quality_score": review.overall_quality_score,
        "improvements_made": review.improvements_made,
        "status": review.status,
        "reviewed_at": review.created_at.isoformat() + "Z",
    }


@quality_api_router.get(
    "/{deliverable_id}",
    summary="Get Quality Review Report",
    dependencies=[Depends(require_permissions([PermissionCode.RESEARCH_READ]))],
)
async def get_quality_report(deliverable_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    """Fetch quality review report for a deliverable."""
    service = AgencyQAService(db)
    review = await service.get_review_by_deliverable_id(deliverable_id=deliverable_id)
    return {
        "id": str(review.id),
        "deliverable_id": str(review.deliverable_id),
        "overall_quality_score": review.overall_quality_score,
        "status": review.status,
        "improvements_made": review.improvements_made,
    }
