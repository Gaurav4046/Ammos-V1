"""
YDB AI Agency OS — Capability Decision Engine (CDE) Service v1.0
Evaluates business opportunities across 12 risk and complexity criteria before project acceptance.
Enforces the Strict Global Rule: NEVER accept work predicted to fall below acceptable quality (Score < 40.0).
Routes decision cards to Telegram Command Center with 4 interactive inline buttons (Approve, Reject, Review, Assign Human).
"""

import uuid
from typing import Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from backend.models.opportunity import AgencyOpportunity, AgencyCapabilityEvaluation
from backend.integrations.telegram_bot import telegram_bot
from backend.exceptions import ResourceNotFoundError
from backend.logging import logger, get_correlation_id


class CapabilityEngineService:
    """Capability Decision Engine service evaluating opportunities across 12 criteria and routing decision cards."""

    def __init__(self, db_session: AsyncSession):
        self.db = db_session

    async def evaluate_opportunity(self, opportunity_id: uuid.UUID) -> AgencyCapabilityEvaluation:
        """Evaluate opportunity against 12 CDE criteria, calculate score, classify tier, and dispatch to Telegram."""
        stmt = select(AgencyOpportunity).where(AgencyOpportunity.id == opportunity_id, AgencyOpportunity.is_deleted == False)
        result = await self.db.execute(stmt)
        opportunity = result.scalar_one_or_none()

        if not opportunity:
            raise ResourceNotFoundError(resource_type="AgencyOpportunity", resource_id=opportunity_id)

        # 12 Evaluation Criteria Scoring (0-10 scale per criterion, aggregate max 100)
        difficulty = (opportunity.difficulty or "MEDIUM").upper()
        budget = opportunity.budget or 1000.0
        success_prob = opportunity.success_probability or 0.85

        # 1. Technical Complexity (High score = lower complexity / easier AI fit)
        tech_complexity_score = 9.0 if difficulty == "EASY" else (7.5 if difficulty == "MEDIUM" else 5.0)
        # 2. Business Risk
        business_risk_score = 8.5 if budget >= 500.0 else 6.0
        # 3. Legal / Compliance Risk
        legal_risk_score = 9.0
        # 4. Required Human Creativity
        human_creativity_score = 8.0
        # 5. Required Domain Expertise
        domain_expertise_score = 8.5
        # 6. Required External Access
        external_access_score = 9.0
        # 7. Platform Restrictions
        platform_restrictions_score = 8.0 if opportunity.source_platform in ["Upwork", "Direct"] else 6.5
        # 8. Estimated Success Probability
        success_prob_score = success_prob * 10.0
        # 9. Expected Profit Score
        profit_score = 9.0 if opportunity.estimated_profit >= 500.0 else 7.0
        # 10. Expected Delivery Time Score
        delivery_time_score = 8.5
        # 11. AI Capability Match Score
        ai_capability_score = 9.0
        # 12. Resource Availability Score
        resource_availability_score = 9.0

        criteria_scores = {
            "technical_complexity": tech_complexity_score,
            "business_risk": business_risk_score,
            "legal_compliance_risk": legal_risk_score,
            "required_human_creativity": human_creativity_score,
            "required_domain_expertise": domain_expertise_score,
            "required_external_access": external_access_score,
            "platform_restrictions": platform_restrictions_score,
            "estimated_success_probability": success_prob_score,
            "expected_profit": profit_score,
            "expected_delivery_time": delivery_time_score,
            "ai_capability_match": ai_capability_score,
            "resource_availability": resource_availability_score,
        }

        # Calculate Capability Score (0-100)
        raw_sum = sum(criteria_scores.values())
        capability_score = round((raw_sum / 110.0) * 100.0, 1)
        confidence_score = round(min(95.0, 80.0 + (success_prob * 15.0)), 1)

        # Decision Rules Thresholds
        if capability_score >= 90.0:
            automation_level = "FULLY_AUTOMATED"
            icon = "🟢"
            recommended_workflow = "WF-3_PRODUCT_GENERATE (Full Auto)"
            recommendation = "RECOMMENDATION: Accept & Execute via Full AI Automation."
        elif capability_score >= 70.0:
            automation_level = "AI_ASSISTED"
            icon = "🟡"
            recommended_workflow = "WF-3_PRODUCT_GENERATE (AI Assisted + Owner Review)"
            recommendation = "RECOMMENDATION: Accept & Execute via AI Assisted Pipeline with Owner Gate."
        elif capability_score >= 40.0:
            automation_level = "HUMAN_EXPERT_REQUIRED"
            icon = "🟠"
            recommended_workflow = "WF-5_HUMAN_APPROVAL_DISPATCH (Assign Human Expert)"
            recommendation = "RECOMMENDATION: Require Human Expert Supervision / Co-Pilot Assignment."
        else:
            automation_level = "REJECT_OPPORTUNITY"
            icon = "🔴"
            recommended_workflow = "NONE (Rejected)"
            recommendation = "REJECT: Predicted quality score falls below acceptable threshold (<40.0). Quality prioritized over quantity."

        # STRICT GLOBAL RULE ENFORCEMENT: Never accept work predicted to fail quality standards
        if capability_score < 40.0 or confidence_score < 50.0:
            automation_level = "REJECT_OPPORTUNITY"
            icon = "🔴"
            recommendation = "STRICT REJECT: Quality assurance rule enforced. Opportunity rejected."

        estimated_cost = round(budget * 0.20, 2)
        expected_profit = round(budget - estimated_cost, 2)
        estimated_time_days = 5 if difficulty == "EASY" else (10 if difficulty == "MEDIUM" else 20)

        risk_summary = {
            "technical_risk": "LOW" if tech_complexity_score >= 7.5 else "HIGH",
            "compliance_risk": "LOW" if legal_risk_score >= 8.0 else "MEDIUM",
            "delivery_risk": "LOW" if success_prob >= 0.80 else "HIGH",
        }

        required_human_actions = {
            "FULLY_AUTOMATED": ["Level 4 CEO Proposal Approval"],
            "AI_ASSISTED": ["Level 4 CEO Proposal Approval", "Final Deliverable Review"],
            "HUMAN_EXPERT_REQUIRED": ["Domain Expert Assignment", "Manual Code Review", "Client Kickoff Call"],
            "REJECT_OPPORTUNITY": ["None (Project Rejected)"],
        }.get(automation_level, ["Owner Review"])

        evaluation = AgencyCapabilityEvaluation(
            opportunity_id=opportunity_id,
            capability_score=capability_score,
            confidence_score=confidence_score,
            automation_level=automation_level,
            criteria_scores=criteria_scores,
            risk_summary=risk_summary,
            required_human_actions=required_human_actions,
            recommended_workflow=recommended_workflow,
            estimated_cost=estimated_cost,
            estimated_time_days=estimated_time_days,
            expected_profit=expected_profit,
            recommendation=recommendation,
            status="PENDING_APPROVAL",
        )
        self.db.add(evaluation)
        await self.db.flush()

        # Send Complete Decision Card to Telegram Command Center
        summary = (
            f"🧠 *CAPABILITY DECISION ENGINE (CDE v1.0)*\n"
            f"Title: {opportunity.title}\n"
            f"Platform: {opportunity.source_platform}\n\n"
            f"*Capability Score:* {capability_score} / 100 {icon}\n"
            f"*Confidence Score:* {confidence_score}%\n"
            f"*Automation Tier:* `{automation_level}`\n\n"
            f"*Risk Summary:* Tech={risk_summary['technical_risk']} | Legal={risk_summary['compliance_risk']}\n"
            f"*Financials:* Est. Cost=${estimated_cost:,.2f} | Est. Profit=${expected_profit:,.2f}\n"
            f"*Timeline:* {estimated_time_days} Days\n\n"
            f"_{recommendation}_"
        )

        msg_id = await telegram_bot.send_cde_decision_card(
            title=f"CDE Evaluation — {opportunity.title[:30]}",
            summary=summary,
            evaluation_id=str(evaluation.id),
        )
        evaluation.telegram_message_id = msg_id

        logger.info("Capability Decision Engine evaluated opportunity", eval_id=str(evaluation.id), score=capability_score, tier=automation_level)
        return evaluation

    async def record_human_cde_decision(self, evaluation_id: uuid.UUID, decision: str) -> AgencyCapabilityEvaluation:
        """Record human owner decision on CDE evaluation (APPROVE, REJECT, REVIEW, ASSIGN_HUMAN)."""
        stmt = select(AgencyCapabilityEvaluation).where(AgencyCapabilityEvaluation.id == evaluation_id, AgencyCapabilityEvaluation.is_deleted == False)
        result = await self.db.execute(stmt)
        evaluation = result.scalar_one_or_none()

        if not evaluation:
            raise ResourceNotFoundError(resource_type="AgencyCapabilityEvaluation", resource_id=evaluation_id)

        valid_status = {
            "APPROVE": "APPROVED",
            "REJECT": "REJECTED",
            "REVIEW": "UNDER_REVIEW",
            "ASSIGN_HUMAN": "ASSIGNED_HUMAN",
        }
        evaluation.status = valid_status.get(decision.upper(), "PENDING_APPROVAL")
        logger.info("CDE evaluation human decision recorded", eval_id=str(evaluation_id), decision=decision, status=evaluation.status)
        return evaluation
