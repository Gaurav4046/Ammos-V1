"""
YDB AI Agency OS — Module 12: Business Growth Intelligence API Controller
Version: 1.0
Exposes endpoints for generating proactive business growth recommendations and market gap analysis.
"""

from typing import List
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from backend.database import get_db
from backend.services.growth_intelligence_service import GrowthIntelligenceService
from backend.middleware.authorization import require_permissions
from backend.permissions.roles import PermissionCode

growth_api_router = APIRouter(prefix="/agency/growth", tags=["Business Growth Intelligence"])


@growth_api_router.post(
    "/generate",
    status_code=status.HTTP_201_CREATED,
    summary="Generate Proactive Business Growth Suggestions",
    dependencies=[Depends(require_permissions([PermissionCode.RESEARCH_SUBMIT]))],
)
async def generate_growth(db: AsyncSession = Depends(get_db)):
    """Generate strategic growth recommendations across new services, products, revenue ops, and cost reduction."""
    service = GrowthIntelligenceService(db)
    suggestions = await service.generate_growth_suggestions()
    return [
        {
            "id": str(item.id),
            "suggestion_type": item.suggestion_type,
            "title": item.title,
            "description": item.description,
            "estimated_revenue_impact": item.estimated_revenue_impact,
            "implementation_difficulty": item.implementation_difficulty,
            "status": item.status,
            "created_at": item.created_at.isoformat() + "Z",
        }
        for item in suggestions
    ]


@growth_api_router.get(
    "/suggestions",
    summary="Get Active Business Growth Suggestions",
    dependencies=[Depends(require_permissions([PermissionCode.RESEARCH_READ]))],
)
async def get_suggestions(db: AsyncSession = Depends(get_db)):
    """Fetch active growth suggestions."""
    service = GrowthIntelligenceService(db)
    suggestions = await service.get_active_suggestions()
    return [
        {
            "id": str(item.id),
            "suggestion_type": item.suggestion_type,
            "title": item.title,
            "description": item.description,
            "estimated_revenue_impact": item.estimated_revenue_impact,
            "implementation_difficulty": item.implementation_difficulty,
            "status": item.status,
        }
        for item in suggestions
    ]
