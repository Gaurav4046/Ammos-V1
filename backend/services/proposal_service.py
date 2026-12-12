"""
YDB AI Agency OS — Module 3: Proposal Intelligence Service
Version: 1.0
Generates unique, highly human-sounding proposals tailored to client problems.
STRICT RULE: Proposals are NEVER auto-submitted; sent to Telegram Command Center for Level 4 CEO Approval.
"""

import uuid
from typing import Optional, Dict, Any, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from backend.models.opportunity import AgencyOpportunity, AgencyRequirementAnalysis, AgencyProposal
from backend.services.requirement_service import RequirementService
from backend.core.ai_router import ai_router
from agents.prompt_loader import prompt_loader
from backend.integrations.telegram_bot import telegram_bot
from backend.exceptions import ResourceNotFoundError
from backend.logging import logger, get_correlation_id


class ProposalService:
    """Service handling human-like proposal generation and approval routing."""

    def __init__(self, db_session: AsyncSession):
        self.db = db_session
        self.ai_provider = ai_router.get_provider()

    async def generate_proposal(self, opportunity_id: uuid.UUID) -> AgencyProposal:
        """Generate a unique human-sounding proposal and route to Telegram for Approval."""
        stmt = select(AgencyOpportunity).where(AgencyOpportunity.id == opportunity_id, AgencyOpportunity.is_deleted == False)
        result = await self.db.execute(stmt)
        opp = result.scalar_one_or_none()

        if not opp:
            raise ResourceNotFoundError(resource_type="AgencyOpportunity", resource_id=opportunity_id)

        # Get Requirement Analysis
        req_service = RequirementService(self.db)
        req_analysis = await req_service.get_analysis_by_opportunity_id(opportunity_id)

        # Load Proposal Prompt Template
        variables = {
            "title": opp.title,
            "client_name": opp.client_name or "Valued Client",
            "executive_summary": req_analysis.executive_summary,
            "project_scope": req_analysis.project_scope,
            "deliverables": str(req_analysis.deliverables),
            "budget": req_analysis.estimated_cost,
        }
        system_prompt = await prompt_loader.load_prompt_template("agency/proposal_generation_prompt.md", variables)
        prompt = f"Write a tailored, highly human proposal for '{opp.title}' solving the client's problem."

        ai_response = await self.ai_provider.generate_text(prompt=prompt, system_prompt=system_prompt)

        if ai_response and not ai_response.startswith("[OFFLINE_FALLBACK]"):
            proposal_text = ai_response
        else:
            proposal_text = (
                f"Hi {opp.client_name or 'there'},\n\n"
                f"I reviewed your requirements for '{opp.title}' (Scope: {req_analysis.project_scope[:200]}).\n\n"
                f"**Delivery Plan:**\n"
                f"1. **Architecture & Design:** Implement scalable modular components matching your requirements.\n"
                f"2. **Execution & QA Gate:** Continuous testing & AST security checks (Score >= 75.0).\n"
                f"3. **Handover Package:** Deliverables ZIP, test suite, and deployment guide.\n\n"
                f"**Proposed Investment:** ${req_analysis.estimated_cost:,.2f}\n"
                f"**Estimated Delivery:** {req_analysis.estimated_timeline}"
            )

        proposal = AgencyProposal(
            opportunity_id=opportunity_id,
            proposal_text=proposal_text,
            proposed_price=req_analysis.estimated_cost,
            proposed_timeline=req_analysis.estimated_timeline,
            status="PENDING_APPROVAL",  # NEVER AUTO-SUBMITTED!
        )
        self.db.add(proposal)
        await self.db.flush()

        # Route approval card to Telegram Command Center
        msg_id = await telegram_bot.send_approval_request(
            title=opp.title,
            summary=proposal_text,
            entity_type="CLIENT_PROPOSAL",
            entity_id=str(proposal.id),
            proposed_price=proposal.proposed_price,
            proposed_timeline=proposal.proposed_timeline,
        )
        proposal.telegram_message_id = msg_id

        logger.info("Human-like proposal generated & routed to Telegram for approval", proposal_id=str(proposal.id))
        return proposal

    async def approve_proposal(self, proposal_id: uuid.UUID) -> AgencyProposal:
        """Approve proposal for delivery/submission."""
        stmt = select(AgencyProposal).where(AgencyProposal.id == proposal_id, AgencyProposal.is_deleted == False)
        result = await self.db.execute(stmt)
        proposal = result.scalar_one_or_none()

        if not proposal:
            raise ResourceNotFoundError(resource_type="AgencyProposal", resource_id=proposal_id)

        proposal.status = "APPROVED"
        logger.info("Proposal approved by human owner", proposal_id=str(proposal_id))
        return proposal
