"""
YDB AI Agency OS — Module 8: Upload Assistant Service
Version: 1.0
Prepares upload packages, instructions, captions, tags, and dispatches to Telegram for platforms without API automation.
Owner performs ONLY the final click/upload!
"""

import uuid
from typing import Optional, List, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from backend.models.opportunity import AgencyProposal, AgencyUploadPackage
from backend.integrations.telegram_bot import telegram_bot
from backend.exceptions import ResourceNotFoundError
from backend.logging import logger, get_correlation_id


class UploadAssistantService:
    """Service preparing upload bundles for restricted platforms and dispatching Telegram guides."""

    def __init__(self, db_session: AsyncSession):
        self.db = db_session

    async def prepare_upload_package(
        self,
        proposal_id: uuid.UUID,
        platform_name: str = "Restricted Platform",
    ) -> AgencyUploadPackage:
        """Package files, generate upload instructions, tags, captions, and notify Telegram."""
        stmt = select(AgencyProposal).where(AgencyProposal.id == proposal_id, AgencyProposal.is_deleted == False)
        result = await self.db.execute(stmt)
        proposal = result.scalar_one_or_none()

        if not proposal:
            raise ResourceNotFoundError(resource_type="AgencyProposal", resource_id=proposal_id)

        package_name = f"Delivery Package for Proposal #{str(proposal.id)[:8]}"
        file_paths = {
            "main_bundle": f"/artifacts/packages/{proposal_id}/agency_deliverables.zip",
            "documentation": f"/artifacts/packages/{proposal_id}/system_docs.pdf",
        }
        instructions = (
            f"1. Login to {platform_name} Dashboard.\n"
            f"2. Navigate to Deliverables / Order Submission section.\n"
            f"3. Attach file: agency_deliverables.zip\n"
            f"4. Copy & paste generated description & tags below.\n"
            f"5. Click Submit Order!"
        )
        captions = f"🚀 Professional {platform_name} Order Delivery — High Quality Asset Package."
        descriptions = (
            f"Here is your completed deliverable package for Proposal #{str(proposal.id)[:8]}. "
            f"Includes production source files, documentation, and QA audit report."
        )
        tags = {"keywords": ["digital_agency", "delivery", "ydb_ai_os", "quality_certified"]}

        package = AgencyUploadPackage(
            proposal_id=proposal_id,
            platform_name=platform_name,
            package_name=package_name,
            file_paths=file_paths,
            upload_instructions=instructions,
            captions=captions,
            descriptions=descriptions,
            tags=tags,
            status="READY_FOR_OWNER_UPLOAD",
        )
        self.db.add(package)
        await self.db.flush()

        # Send Telegram notification card to Owner
        summary = (
            f"📁 *MANUAL UPLOAD PACKAGE READY*\n"
            f"Platform: {platform_name}\n\n"
            f"*Instructions:*\n{instructions}\n\n"
            f"*Caption:*\n{captions}"
        )
        await telegram_bot.send_interactive_card(
            title=f"Manual Upload Package ({platform_name})",
            summary=summary,
            entity_type="UPLOAD_PACKAGE",
            entity_id=str(package.id),
        )

        logger.info("Upload package prepared and dispatched to Telegram", package_id=str(package.id), platform=platform_name)
        return package

    async def get_package_by_id(self, package_id: uuid.UUID) -> AgencyUploadPackage:
        """Fetch upload package details."""
        stmt = select(AgencyUploadPackage).where(AgencyUploadPackage.id == package_id, AgencyUploadPackage.is_deleted == False)
        result = await self.db.execute(stmt)
        package = result.scalar_one_or_none()

        if not package:
            raise ResourceNotFoundError(resource_type="AgencyUploadPackage", resource_id=package_id)

        return package
