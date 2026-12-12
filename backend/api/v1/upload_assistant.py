"""
YDB AI Agency OS — Module 8: Upload Assistant API Controller
Version: 1.0
Exposes endpoints for packaging manual uploads, generating captions/tags, and retrieving upload guides.
"""

import uuid
from typing import Optional
from fastapi import APIRouter, Depends, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from backend.database import get_db
from backend.services.upload_assistant_service import UploadAssistantService
from backend.middleware.authorization import require_permissions
from backend.permissions.roles import PermissionCode

upload_api_router = APIRouter(prefix="/agency/upload_assistant", tags=["Upload Assistant"])


class PackageUploadRequest(BaseModel):
    platform_name: str = "Restricted Platform"


@upload_api_router.post(
    "/{proposal_id}/package",
    status_code=status.HTTP_201_CREATED,
    summary="Package Upload Assets & Send Guide to Telegram",
    dependencies=[Depends(require_permissions([PermissionCode.PRODUCT_CREATE]))],
)
async def package_upload(
    proposal_id: uuid.UUID,
    body: Optional[PackageUploadRequest] = None,
    db: AsyncSession = Depends(get_db),
):
    """Package deliverables, generate upload instructions, tags, captions, and send to Telegram Command Center."""
    service = UploadAssistantService(db)
    platform = body.platform_name if body else "Restricted Platform"
    package = await service.prepare_upload_package(proposal_id=proposal_id, platform_name=platform)
    return {
        "id": str(package.id),
        "proposal_id": str(package.proposal_id),
        "platform_name": package.platform_name,
        "package_name": package.package_name,
        "file_paths": package.file_paths,
        "upload_instructions": package.upload_instructions,
        "captions": package.captions,
        "descriptions": package.descriptions,
        "tags": package.tags,
        "status": package.status,
        "created_at": package.created_at.isoformat() + "Z",
    }


@upload_api_router.get(
    "/{package_id}",
    summary="Get Upload Package Details",
    dependencies=[Depends(require_permissions([PermissionCode.PRODUCT_READ]))],
)
async def get_upload_package(package_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    """Fetch upload package details and instructions."""
    service = UploadAssistantService(db)
    package = await service.get_package_by_id(package_id=package_id)
    return {
        "id": str(package.id),
        "proposal_id": str(package.proposal_id),
        "platform_name": package.platform_name,
        "package_name": package.package_name,
        "file_paths": package.file_paths,
        "upload_instructions": package.upload_instructions,
        "captions": package.captions,
        "descriptions": package.descriptions,
        "tags": package.tags,
        "status": package.status,
    }
