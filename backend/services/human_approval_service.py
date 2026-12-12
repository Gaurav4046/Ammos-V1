"""
YDB AI Agency OS — Module 6: Human Approval System Service
Version: 1.0
Implements Minimal Human Interventions Rule. Requests human approval ONLY when required by policy:
1. Proposal approval
2. Budget approval
3. Client question
4. Final delivery
5. Platform restriction / upload assistant
6. Payment confirmation
Everything else remains 100% automated.
"""

import uuid
from typing import Optional, List, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from backend.models.opportunity import AgencyHumanApproval
from backend.integrations.telegram_bot import telegram_bot
from backend.exceptions import ResourceNotFoundError
from backend.logging import logger, get_correlation_id


class HumanApprovalService:
    """Service orchestrating minimal human interventions and Telegram approval gates."""

    def __init__(self, db_session: AsyncSession):
        self.db = db_session

    async def request_human_approval(
        self,
        approval_type: str,
        entity_type: str,
        entity_id: str,
        summary: str,
        proposed_price: float = 0.0,
        proposed_timeline: str = "N/A",
    ) -> AgencyHumanApproval:
        """Create human approval request and dispatch card to Telegram Command Center."""
        approval = AgencyHumanApproval(
            approval_type=approval_type,
            entity_type=entity_type,
            entity_id=entity_id,
            summary=summary,
            status="PENDING",
        )
        self.db.add(approval)
        await self.db.flush()

        # Send Telegram notification
        msg_id = await telegram_bot.send_approval_request(
            title=f"[{approval_type}] {entity_type} #{entity_id[:8]}",
            summary=summary,
            entity_type=entity_type,
            entity_id=entity_id,
            proposed_price=proposed_price,
            proposed_timeline=proposed_timeline,
        )
        approval.telegram_message_id = msg_id

        logger.info(
            "Human approval requested via Telegram Command Center",
            approval_id=str(approval.id),
            approval_type=approval_type,
        )
        return approval

    async def record_human_decision(self, approval_id: uuid.UUID, decision: str) -> AgencyHumanApproval:
        """Record human approval decision (APPROVED, REJECTED, REVISED)."""
        stmt = select(AgencyHumanApproval).where(AgencyHumanApproval.id == approval_id, AgencyHumanApproval.is_deleted == False)
        result = await self.db.execute(stmt)
        approval = result.scalar_one_or_none()

        if not approval:
            raise ResourceNotFoundError(resource_type="AgencyHumanApproval", resource_id=approval_id)

        approval.status = decision.upper()
        logger.info("Human approval decision recorded", approval_id=str(approval_id), decision=approval.status)
        return approval

    async def get_pending_approvals(self) -> List[AgencyHumanApproval]:
        """Fetch list of all pending human approval requests."""
        stmt = select(AgencyHumanApproval).where(
            AgencyHumanApproval.status == "PENDING",
            AgencyHumanApproval.is_deleted == False,
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())
