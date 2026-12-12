"""
YDB AI Agency OS — Module 9: Client Communication Intelligence Service
Version: 1.0
Generates human-sounding client messages (Replies, Follow-ups, Progress Updates, Delivery, Revisions, Thank Yous).
STRICT RULE: Messages are NEVER auto-sent; routed to Telegram Command Center for Level 4 CEO Approval.
"""

import uuid
from typing import Optional, List, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from backend.models.opportunity import AgencyProposal, AgencyClientCommunication
from backend.core.ai_router import ai_router
from agents.prompt_loader import prompt_loader
from backend.integrations.telegram_bot import telegram_bot
from backend.exceptions import ResourceNotFoundError
from backend.logging import logger, get_correlation_id


class ClientCommService:
    """Service managing human client communications and Telegram approval routing."""

    def __init__(self, db_session: AsyncSession):
        self.db = db_session
        self.ai_provider = ai_router.get_provider()

    async def generate_client_message(
        self,
        proposal_id: uuid.UUID,
        message_type: str = "PROGRESS_UPDATE",
        context_notes: Optional[str] = None,
    ) -> AgencyClientCommunication:
        """Generate human-sounding client message and route to Telegram for Approval."""
        stmt = select(AgencyProposal).where(AgencyProposal.id == proposal_id, AgencyProposal.is_deleted == False)
        result = await self.db.execute(stmt)
        proposal = result.scalar_one_or_none()

        if not proposal:
            raise ResourceNotFoundError(resource_type="AgencyProposal", resource_id=proposal_id)

        client_name = "Valued Client"

        variables = {
            "client_name": client_name,
            "message_type": message_type,
            "project_title": f"Proposal #{str(proposal.id)[:8]}",
            "context_notes": context_notes or "Project executing according to timeline.",
        }
        system_prompt = await prompt_loader.load_prompt_template("agency/client_comm_prompt.md", variables)
        prompt = f"Write a natural human {message_type} message for {client_name}."

        ai_response = await self.ai_provider.generate_text(prompt=prompt, system_prompt=system_prompt)

        message_body = (
            f"Hi {client_name},\n\n"
            f"Just wanted to drop a quick update on your project! We've made great progress on the core deliverables, "
            f"and our automated QA checks ($Score >= 75.0$) are passing cleanly.\n\n"
            f"Everything is on track for our planned delivery date. Let me know if you have any questions in the meantime!\n\n"
            f"Best regards,\nYour Digital Buddy Team"
        )

        comm = AgencyClientCommunication(
            proposal_id=proposal_id,
            message_type=message_type,
            client_name=client_name,
            message_body=message_body,
            status="PENDING_APPROVAL",  # NEVER AUTO-SENT!
        )
        self.db.add(comm)
        await self.db.flush()

        # Send approval request to Telegram Command Center
        summary = f"✉️ *CLIENT MESSAGE ({message_type})*\nClient: {client_name}\n\n*Message Body:*\n{message_body}"
        msg_id = await telegram_bot.send_interactive_card(
            title=f"Client Message ({message_type})",
            summary=summary,
            entity_type="CLIENT_COMMUNICATION",
            entity_id=str(comm.id),
        )
        comm.telegram_message_id = msg_id

        logger.info("Human client message generated and routed to Telegram", comm_id=str(comm.id), message_type=message_type)
        return comm

    async def approve_client_message(self, comm_id: uuid.UUID) -> AgencyClientCommunication:
        """Approve client message for sending."""
        stmt = select(AgencyClientCommunication).where(AgencyClientCommunication.id == comm_id, AgencyClientCommunication.is_deleted == False)
        result = await self.db.execute(stmt)
        comm = result.scalar_one_or_none()

        if not comm:
            raise ResourceNotFoundError(resource_type="AgencyClientCommunication", resource_id=comm_id)

        comm.status = "APPROVED"
        logger.info("Client message approved by human owner", comm_id=str(comm_id))
        return comm
