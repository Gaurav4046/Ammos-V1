"""
YDB AI Agency OS — Module 10: Portfolio Intelligence API Controller
Version: 1.0
Exposes endpoints for generating post-project Case Studies, Portfolio Entries, and Social Media Marketing Assets.
"""

import uuid
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from backend.database import get_db
from backend.services.portfolio_service import PortfolioService
from backend.middleware.authorization import require_permissions
from backend.permissions.roles import PermissionCode

portfolio_api_router = APIRouter(prefix="/agency/portfolio", tags=["Portfolio Intelligence"])


@portfolio_api_router.post(
    "/{proposal_id}/generate",
    status_code=status.HTTP_201_CREATED,
    summary="Generate Post-Project Case Study & Social Media Assets",
    dependencies=[Depends(require_permissions([PermissionCode.PRODUCT_CREATE]))],
)
async def generate_portfolio(proposal_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    """Automatically generate Case Study, Portfolio Entry, Website Update, LinkedIn/Instagram Posts & Video Script."""
    service = PortfolioService(db)
    item = await service.generate_portfolio_assets(proposal_id=proposal_id)
    return {
        "id": str(item.id),
        "proposal_id": str(item.proposal_id),
        "project_name": item.project_name,
        "case_study_payload": item.case_study_payload,
        "portfolio_entry_payload": item.portfolio_entry_payload,
        "website_update_payload": item.website_update_payload,
        "social_posts": item.social_posts,
        "video_script": item.video_script,
        "achievement_report": item.achievement_report,
        "status": item.status,
        "created_at": item.created_at.isoformat() + "Z",
    }


@portfolio_api_router.get(
    "/{proposal_id}",
    summary="Get Portfolio Intelligence Assets",
    dependencies=[Depends(require_permissions([PermissionCode.PRODUCT_READ]))],
)
async def get_portfolio(proposal_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    """Fetch portfolio intelligence assets for a proposal."""
    service = PortfolioService(db)
    item = await service.get_portfolio_item_by_proposal_id(proposal_id=proposal_id)
    return {
        "id": str(item.id),
        "proposal_id": str(item.proposal_id),
        "project_name": item.project_name,
        "case_study_payload": item.case_study_payload,
        "portfolio_entry_payload": item.portfolio_entry_payload,
        "website_update_payload": item.website_update_payload,
        "social_posts": item.social_posts,
        "video_script": item.video_script,
        "achievement_report": item.achievement_report,
        "status": item.status,
    }
