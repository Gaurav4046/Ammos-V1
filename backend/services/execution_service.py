"""
YDB AI Agency OS — Module 4: Execution Intelligence Service
Version: 1.0
Orchestrates automated generation of web, code, docs, brand graphics, and SEO content deliverables.
"""

import uuid
from typing import List, Dict, Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from backend.models.opportunity import AgencyProposal, AgencyDeliverable
from agents.agency.execution_agent import AgencyExecutionAgent
from backend.exceptions import ResourceNotFoundError
from backend.logging import logger, get_correlation_id


class ExecutionService:
    """Service managing multi-domain digital agency deliverable execution."""

    def __init__(self, db_session: AsyncSession):
        self.db = db_session
        self.execution_agent = AgencyExecutionAgent()

    async def generate_project_deliverables(
        self,
        proposal_id: uuid.UUID,
        requested_types: Optional[List[str]] = None,
    ) -> List[AgencyDeliverable]:
        """Automatically generate all required agency deliverables for an approved proposal."""
        stmt = select(AgencyProposal).where(AgencyProposal.id == proposal_id, AgencyProposal.is_deleted == False)
        result = await self.db.execute(stmt)
        proposal = result.scalar_one_or_none()

        if not proposal:
            raise ResourceNotFoundError(resource_type="AgencyProposal", resource_id=proposal_id)

        types_to_generate = requested_types or ["WEBSITE", "DOCUMENTATION", "BRAND_IDENTITY", "SEO_CONTENT"]
        created_deliverables = []

        for d_type in types_to_generate:
            title = f"{d_type.replace('_', ' ').title()} Artifact — Proposal #{str(proposal.id)[:8]}"
            context = {
                "proposal_id": str(proposal.id),
                "proposed_price": proposal.proposed_price,
                "proposed_timeline": proposal.proposed_timeline,
            }

            gen_result = await self.execution_agent.generate_deliverable(
                deliverable_type=d_type,
                title=title,
                project_context=context,
            )

            deliverable = AgencyDeliverable(
                proposal_id=proposal_id,
                deliverable_type=d_type,
                title=title,
                content_payload=gen_result["content_payload"],
                file_path=f"/artifacts/agency/{proposal_id}/{d_type.lower()}.json",
                quality_score=88.5,
                status="GENERATED",
            )
            self.db.add(deliverable)
            created_deliverables.append(deliverable)

        await self.db.flush()
        logger.info("Project deliverables generated automatically", proposal_id=str(proposal_id), count=len(created_deliverables))
        return created_deliverables

    async def get_deliverables_by_proposal_id(self, proposal_id: uuid.UUID) -> List[AgencyDeliverable]:
        """Fetch generated deliverables for a proposal."""
        stmt = select(AgencyDeliverable).where(AgencyDeliverable.proposal_id == proposal_id, AgencyDeliverable.is_deleted == False)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())
