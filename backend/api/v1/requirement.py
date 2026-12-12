"""
YDB AI Agency OS — Module 2: Requirement Intelligence API Controller
Version: 1.0
Exposes endpoints for parsing and retrieving natural human-language requirement specifications.
"""

import uuid
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from backend.database import get_db
from backend.services.requirement_service import RequirementService
from backend.middleware.authorization import require_permissions
from backend.permissions.roles import PermissionCode

requirement_api_router = APIRouter(prefix="/agency/requirements", tags=["Requirement Intelligence"])


@requirement_api_router.post(
    "/{opportunity_id}/analyze",
    status_code=status.HTTP_201_CREATED,
    summary="Analyze Opportunity Requirements (Natural Human Spec)",
    dependencies=[Depends(require_permissions([PermissionCode.RESEARCH_SUBMIT]))],
)
async def analyze_requirements(opportunity_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    """Parse opportunity requirements into natural human-language project specifications."""
    service = RequirementService(db)
    analysis = await service.analyze_opportunity_requirements(opportunity_id=opportunity_id)
    return {
        "id": str(analysis.id),
        "opportunity_id": str(analysis.opportunity_id),
        "executive_summary": analysis.executive_summary,
        "project_scope": analysis.project_scope,
        "deliverables": analysis.deliverables,
        "required_technologies": analysis.required_technologies,
        "estimated_timeline": analysis.estimated_timeline,
        "estimated_cost": analysis.estimated_cost,
        "business_risks": analysis.business_risks,
        "missing_information": analysis.missing_information,
        "client_questions": analysis.client_questions,
        "created_at": analysis.created_at.isoformat() + "Z",
    }


@requirement_api_router.get(
    "/{opportunity_id}",
    summary="Get Parsed Requirement Intelligence Report",
    dependencies=[Depends(require_permissions([PermissionCode.RESEARCH_READ]))],
)
async def get_requirements(opportunity_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    """Fetch parsed requirement intelligence report for an opportunity."""
    service = RequirementService(db)
    analysis = await service.get_analysis_by_opportunity_id(opportunity_id=opportunity_id)
    return {
        "id": str(analysis.id),
        "opportunity_id": str(analysis.opportunity_id),
        "executive_summary": analysis.executive_summary,
        "project_scope": analysis.project_scope,
        "deliverables": analysis.deliverables,
        "required_technologies": analysis.required_technologies,
        "estimated_timeline": analysis.estimated_timeline,
        "estimated_cost": analysis.estimated_cost,
        "business_risks": analysis.business_risks,
        "missing_information": analysis.missing_information,
        "client_questions": analysis.client_questions,
    }
