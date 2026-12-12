"""
YDB AI Agency OS — Module 11: Learning Intelligence API Controller
Version: 1.0
Exposes endpoints for post-project retrospective analysis and agency-wide performance insights.
"""

import uuid
from typing import Optional
from fastapi import APIRouter, Depends, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from backend.database import get_db
from backend.services.agency_learning_service import AgencyLearningService
from backend.middleware.authorization import require_permissions
from backend.permissions.roles import PermissionCode

learning_api_router = APIRouter(prefix="/agency/learning", tags=["Learning Intelligence"])


class AnalyzeLearningRequest(BaseModel):
    client_rating: float = 5.0
    time_taken_days: int = 12


@learning_api_router.post(
    "/{proposal_id}/analyze",
    status_code=status.HTTP_201_CREATED,
    summary="Process Post-Project Learning Loop & Prompt Optimization",
    dependencies=[Depends(require_permissions([PermissionCode.RESEARCH_SUBMIT]))],
)
async def analyze_learning(
    proposal_id: uuid.UUID,
    body: Optional[AnalyzeLearningRequest] = None,
    db: AsyncSession = Depends(get_db),
):
    """Analyze completed project outcomes, win rates, profits, and record prompt/workflow optimizations."""
    service = AgencyLearningService(db)
    rating = body.client_rating if body else 5.0
    days = body.time_taken_days if body else 12
    log = await service.analyze_project_learning(proposal_id=proposal_id, client_rating=rating, time_taken_days=days)
    return {
        "id": str(log.id),
        "proposal_id": str(log.proposal_id),
        "proposal_win_rate": log.proposal_win_rate,
        "client_rating": log.client_rating,
        "delivery_quality_score": log.delivery_quality_score,
        "time_taken_days": log.time_taken_days,
        "actual_profit": log.actual_profit,
        "mistakes_logged": log.mistakes_logged,
        "prompt_optimizations": log.prompt_optimizations,
        "workflow_optimizations": log.workflow_optimizations,
        "created_at": log.created_at.isoformat() + "Z",
    }


@learning_api_router.get(
    "/insights",
    summary="Get Agency-Wide Performance & Learning Insights",
    dependencies=[Depends(require_permissions([PermissionCode.RESEARCH_READ]))],
)
async def get_insights(db: AsyncSession = Depends(get_db)):
    """Fetch agency-wide learning insights and continuous improvement metrics."""
    service = AgencyLearningService(db)
    insights = await service.get_agency_learning_insights()
    return insights
