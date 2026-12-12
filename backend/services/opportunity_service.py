"""
YDB AI Agency OS — Module 1: Opportunity Intelligence Service
Version: 1.0
Handles Opportunity discovery, 12-field collection, Opportunity Scoring calculation, ranking, and high-quality filtering.
"""

import uuid
from typing import Optional, Dict, Any, List
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc

from backend.models.opportunity import AgencyOpportunity
from backend.constants import MIN_QUALITY_SCORE
from backend.logging import logger, get_correlation_id


class OpportunityService:
    """Service managing business opportunity discovery, scoring, and ranking."""

    def __init__(self, db_session: AsyncSession):
        self.db = db_session

    def calculate_opportunity_score(
        self,
        budget: Optional[float],
        success_probability: float,
        competition: str,
        difficulty: str,
    ) -> float:
        """
        Compute Opportunity Quality Score (0.0 to 100.0).
        Formula: 40% Budget weight + 35% Success Probability + 15% Low Competition + 10% Low Difficulty.
        """
        budget_val = budget or 500.0
        budget_score = min(100.0, (budget_val / 2000.0) * 100.0)
        prob_score = max(0.0, min(100.0, success_probability * 100.0 if success_probability <= 1.0 else success_probability))

        comp_multiplier = {"LOW": 100.0, "MEDIUM": 70.0, "HIGH": 40.0}.get(competition.upper(), 70.0)
        diff_multiplier = {"EASY": 100.0, "MEDIUM": 75.0, "HARD": 45.0}.get(difficulty.upper(), 75.0)

        score = (0.40 * budget_score) + (0.35 * prob_score) + (0.15 * comp_multiplier) + (0.10 * diff_multiplier)
        return round(min(100.0, max(0.0, score)), 2)

    async def ingest_opportunity(
        self,
        source_platform: str,
        title: str,
        category: str,
        client_name: Optional[str] = None,
        description: Optional[str] = None,
        budget: Optional[float] = None,
        deadline: Optional[datetime] = None,
        required_skills: Optional[dict] = None,
        country: Optional[str] = None,
        language: str = "English",
        difficulty: str = "MEDIUM",
        estimated_profit: float = 0.0,
        competition: str = "MEDIUM",
        success_probability: float = 0.8,
        raw_data: Optional[dict] = None,
    ) -> AgencyOpportunity:
        """Ingest a new business opportunity and compute its Quality Score."""
        score = self.calculate_opportunity_score(
            budget=budget,
            success_probability=success_probability,
            competition=competition,
            difficulty=difficulty,
        )

        quality_status = "HIGH_QUALITY" if score >= MIN_QUALITY_SCORE else "STANDARD"

        opp = AgencyOpportunity(
            source_platform=source_platform,
            client_name=client_name,
            title=title,
            description=description,
            budget=budget,
            deadline=deadline,
            category=category,
            required_skills=required_skills or {},
            country=country,
            language=language,
            difficulty=difficulty,
            estimated_profit=estimated_profit or (budget * 0.7 if budget else 350.0),
            competition=competition,
            success_probability=success_probability,
            opportunity_score=score,
            quality_status=quality_status,
            raw_data=raw_data or {},
        )
        self.db.add(opp)
        await self.db.flush()

        logger.info(
            "Opportunity ingested and scored",
            opp_id=str(opp.id),
            title=title,
            score=score,
            quality_status=quality_status,
        )
        return opp

    async def get_ranked_opportunities(self, min_score: float = 75.0, limit: int = 20) -> List[AgencyOpportunity]:
        """Fetch high-quality opportunities ranked by Opportunity Score descending."""
        stmt = (
            select(AgencyOpportunity)
            .where(
                AgencyOpportunity.opportunity_score >= min_score,
                AgencyOpportunity.is_deleted == False,
            )
            .order_by(desc(AgencyOpportunity.opportunity_score))
            .limit(limit)
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())
