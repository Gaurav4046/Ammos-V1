"""
YDB AI Agency OS — Module 1: Opportunity API Controller
Version: 1.0
Exposes endpoints for opportunity ingestion, scoring, and ranked retrieval.
"""

import uuid
from typing import Optional, List
from datetime import datetime
from fastapi import APIRouter, Depends, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from backend.database import get_db
from backend.services.opportunity_service import OpportunityService
from backend.middleware.authorization import require_permissions
from backend.permissions.roles import PermissionCode

opportunity_api_router = APIRouter(prefix="/agency/opportunities", tags=["Opportunity Intelligence"])


class IngestOpportunityRequest(BaseModel):
    source_platform: str
    title: str
    category: str
    client_name: Optional[str] = None
    description: Optional[str] = None
    budget: Optional[float] = None
    deadline: Optional[datetime] = None
    required_skills: Optional[dict] = None
    country: Optional[str] = None
    language: str = "English"
    difficulty: str = "MEDIUM"
    estimated_profit: float = 0.0
    competition: str = "MEDIUM"
    success_probability: float = 0.8
    raw_data: Optional[dict] = None


@opportunity_api_router.post(
    "/ingest",
    status_code=status.HTTP_201_CREATED,
    summary="Ingest & Score Business Opportunity",
    dependencies=[Depends(require_permissions([PermissionCode.RESEARCH_SUBMIT]))],
)
async def ingest_opportunity(body: IngestOpportunityRequest, db: AsyncSession = Depends(get_db)):
    """Ingest a new business opportunity and compute Opportunity Quality Score."""
    service = OpportunityService(db)
    opp = await service.ingest_opportunity(
        source_platform=body.source_platform,
        title=body.title,
        category=body.category,
        client_name=body.client_name,
        description=body.description,
        budget=body.budget,
        deadline=body.deadline,
        required_skills=body.required_skills,
        country=body.country,
        language=body.language,
        difficulty=body.difficulty,
        estimated_profit=body.estimated_profit,
        competition=body.competition,
        success_probability=body.success_probability,
        raw_data=body.raw_data,
    )
    return {
        "id": str(opp.id),
        "source_platform": opp.source_platform,
        "title": opp.title,
        "category": opp.category,
        "budget": opp.budget,
        "opportunity_score": opp.opportunity_score,
        "quality_status": opp.quality_status,
        "created_at": opp.created_at.isoformat() + "Z",
    }


@opportunity_api_router.get(
    "/ranked",
    summary="Get Ranked High-Quality Opportunities (Score >= 75)",
    dependencies=[Depends(require_permissions([PermissionCode.RESEARCH_READ]))],
)
async def get_ranked_opportunities(min_score: float = 75.0, limit: int = 20, db: AsyncSession = Depends(get_db)):
    """Fetch high-quality opportunities ranked by Opportunity Score descending."""
    service = OpportunityService(db)
    opportunities = await service.get_ranked_opportunities(min_score=min_score, limit=limit)
    return [
        {
            "id": str(opp.id),
            "source_platform": opp.source_platform,
            "client_name": opp.client_name,
            "title": opp.title,
            "budget": opp.budget,
            "category": opp.category,
            "country": opp.country,
            "difficulty": opp.difficulty,
            "estimated_profit": opp.estimated_profit,
            "competition": opp.competition,
            "success_probability": opp.success_probability,
            "opportunity_score": opp.opportunity_score,
            "quality_status": opp.quality_status,
        }
        for opp in opportunities
    ]
