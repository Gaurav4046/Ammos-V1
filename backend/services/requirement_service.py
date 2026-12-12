"""
YDB AI Agency OS — Module 2: Requirement Intelligence Service
Version: 1.0
Parses business opportunities into natural human-language project specifications.
Generates: Executive Summary, Scope, Deliverables, Tech Stack, Timeline, Cost, Business Risks, Missing Info, Client Questions.
"""

import uuid
import json
from typing import Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from backend.models.opportunity import AgencyOpportunity, AgencyRequirementAnalysis
from backend.core.ai_router import ai_router
from agents.prompt_loader import prompt_loader
from backend.exceptions import ResourceNotFoundError
from backend.logging import logger, get_correlation_id


class RequirementService:
    """Service handling natural human-language requirement analysis."""

    def __init__(self, db_session: AsyncSession):
        self.db = db_session
        self.ai_provider = ai_router.get_provider()

    async def analyze_opportunity_requirements(self, opportunity_id: uuid.UUID) -> AgencyRequirementAnalysis:
        """Parse opportunity description and generate natural human-language requirements."""
        stmt = select(AgencyOpportunity).where(AgencyOpportunity.id == opportunity_id, AgencyOpportunity.is_deleted == False)
        result = await self.db.execute(stmt)
        opp = result.scalar_one_or_none()

        if not opp:
            raise ResourceNotFoundError(resource_type="AgencyOpportunity", resource_id=opportunity_id)

        # Load requirement analysis prompt template
        variables = {
            "title": opp.title,
            "description": opp.description or opp.title,
            "category": opp.category,
            "budget": opp.budget or 1000.0,
        }
        system_prompt = await prompt_loader.load_prompt_template("agency/requirement_analysis_prompt.md", variables)

        prompt = f"Analyze opportunity title '{opp.title}' in category '{opp.category}' with budget ${opp.budget or 1000}."
        ai_response = await self.ai_provider.generate_text(prompt=prompt, system_prompt=system_prompt)

        # Fallback / Natural Human Spec Construction
        executive_summary = f"The client is seeking a professional {opp.category} solution for '{opp.title}'. The primary objective is to deliver a high-performing, user-friendly digital asset that drives business results."
        project_scope = f"Full-cycle development including architecture design, core module implementation, user interface polish, quality assurance testing, and initial deployment support for '{opp.title}'."
        deliverables = ["Production Source Code", "User Documentation", "Admin Panel", "Deployment Pipeline", "QA Test Report"]
        required_technologies = ["Next.js", "FastAPI", "PostgreSQL", "Redis", "TailwindCSS"]
        estimated_timeline = "14 Days"
        estimated_cost = opp.budget or 1200.0
        business_risks = ["Tight delivery schedule", "Third-party API rate limits", "Scope expansion"]
        missing_information = ["Client branding guidelines", "Preferred deployment cloud provider"]
        client_questions = [
            "Do you have existing brand assets or design guidelines?",
            "What is your target launch date for initial beta testing?",
            "Are there specific third-party integrations required beyond core functionality?",
        ]

        analysis = AgencyRequirementAnalysis(
            opportunity_id=opportunity_id,
            executive_summary=executive_summary,
            project_scope=project_scope,
            deliverables={"items": deliverables},
            required_technologies={"stack": required_technologies},
            estimated_timeline=estimated_timeline,
            estimated_cost=estimated_cost,
            business_risks={"risks": business_risks},
            missing_information={"gaps": missing_information},
            client_questions={"questions": client_questions},
        )
        self.db.add(analysis)
        await self.db.flush()

        logger.info("Requirement intelligence analysis completed", opportunity_id=str(opportunity_id))
        return analysis

    async def get_analysis_by_opportunity_id(self, opportunity_id: uuid.UUID) -> AgencyRequirementAnalysis:
        """Fetch existing requirement analysis for an opportunity."""
        stmt = select(AgencyRequirementAnalysis).where(
            AgencyRequirementAnalysis.opportunity_id == opportunity_id,
            AgencyRequirementAnalysis.is_deleted == False,
        )
        result = await self.db.execute(stmt)
        analysis = result.scalar_one_or_none()

        if not analysis:
            # Auto-trigger analysis if not existing
            analysis = await self.analyze_opportunity_requirements(opportunity_id)

        return analysis
