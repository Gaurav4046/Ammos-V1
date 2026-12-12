"""
AI Money Machine OS (AMMOS) - Research API Controller
Version: 1.0
Exposes research endpoints (/submit, /evaluate) protected by Level 7 RBAC permissions.
"""

import uuid
from typing import Optional
from fastapi import APIRouter, Depends, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from backend.database import get_db
from backend.services.research_service import ResearchService
from backend.middleware.authorization import require_permissions
from backend.permissions.roles import PermissionCode

research_api_router = APIRouter(prefix="/research", tags=["Research"])


class SubmitResearchRequest(BaseModel):
    topic: str
    target_niche: str
    parameters: Optional[dict] = None


@research_api_router.post(
    "/submit",
    status_code=status.HTTP_201_CREATED,
    summary="Submit Market Research Request",
    dependencies=[Depends(require_permissions([PermissionCode.RESEARCH_SUBMIT]))],
)
async def submit_research(body: SubmitResearchRequest, db: AsyncSession = Depends(get_db)):
    """Submit a new market research request."""
    service = ResearchService(db)
    req = await service.submit_research_request(
        topic=body.topic,
        target_niche=body.target_niche,
        parameters=body.parameters,
    )
    return {
        "id": str(req.id),
        "topic": req.topic,
        "target_niche": req.target_niche,
        "status": req.status,
        "created_at": req.created_at.isoformat() + "Z",
    }


@research_api_router.post(
    "/{request_id}/evaluate",
    summary="Evaluate Opportunity Score (Score >= 75 QA Gate)",
    dependencies=[Depends(require_permissions([PermissionCode.RESEARCH_READ]))],
)
async def evaluate_opportunity(request_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    """Evaluate Opportunity Quality Score against the MIN_QUALITY_SCORE (75.0) QA Gate."""
    service = ResearchService(db)
    opp = await service.evaluate_opportunity_score(request_id=request_id)
    return {
        "id": str(opp.id),
        "request_id": str(opp.request_id),
        "score": opp.score,
        "confidence": opp.confidence,
        "recommendation": opp.recommendation,
        "breakdown": opp.breakdown,
    }
