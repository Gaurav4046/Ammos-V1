"""
AI Money Machine OS (AMMOS) v2 - Wave 6 Marketplace Engines
Implements Opportunity Collector, Deduplicator, Normalizer, Lead Quality Analyzer, and Spam Detection Engine.
"""

from typing import Dict, Any, List, Tuple, Optional
import hashlib
import re
import structlog

from backend.marketplace.models import NormalizedOpportunity

logger = structlog.get_logger("ammos.marketplace.engines")


class SpamDetectionEngine:
    """Detects spam keywords, scam patterns, and incomplete job specifications."""

    SPAM_KEYWORDS = [
        "whatsapp me",
        "wire transfer",
        "telegram scam",
        "guaranteed 1000x",
        "crypto payout only",
        "pay upfront fee",
        "send deposit first",
        "click link shortener",
        "free work test"
    ]

    def is_spam(self, title: str, description: str, budget: float) -> Tuple[bool, str]:
        """
        Evaluate if lead is spam or incomplete.
        Return Tuple[is_spam: bool, reason: str].
        """
        text = f"{title} {description}".lower()

        # 1. Spam Keyword Check
        for kw in self.SPAM_KEYWORDS:
            if kw in text:
                logger.warning("Lead flagged as spam by keyword match", keyword=kw, title=title)
                return True, f"Spam keyword match: '{kw}'"

        # 2. Incomplete Job Specification Check (less than 20 characters)
        if len(description.strip()) < 20:
            logger.warning("Lead rejected for insufficient description length", len=len(description.strip()))
            return True, "Incomplete job specification: description under 20 characters."

        # 3. Suspicious Zero Budget + Vague Title
        if budget == 0.0 and len(title.strip()) < 10:
            return True, "Incomplete job: zero budget with non-descriptive title."

        return False, "Clean legitimate lead."


class OpportunityDeduplicator:
    """Generates SHA-256 fingerprint hashes to reject duplicate opportunities across runs."""

    def __init__(self):
        self._seen_hashes: set = set()

    def generate_fingerprint(self, provider: str, title: str, description: str) -> str:
        """Create SHA-256 fingerprint hash."""
        clean_text = f"{provider.lower().strip()}:{title.lower().strip()}:{description[:100].lower().strip()}"
        return hashlib.sha256(clean_text.encode('utf-8')).hexdigest()

    def is_duplicate(self, opportunity: NormalizedOpportunity) -> bool:
        """Check if opportunity has already been ingested."""
        fp = self.generate_fingerprint(opportunity.provider, opportunity.title, opportunity.description)
        if fp in self._seen_hashes:
            logger.info("Duplicate opportunity rejected", title=opportunity.title, provider=opportunity.provider)
            return True
        self._seen_hashes.add(fp)
        return False

    def clear(self) -> None:
        """Clear fingerprint memory cache."""
        self._seen_hashes.clear()


class LeadQualityAnalyzer:
    """Evaluates completeness, skill match density, and financial viability."""

    def analyze_quality(self, title: str, description: str, budget: float, skills: List[str]) -> Tuple[float, float]:
        """
        Return Tuple[confidence_score (0.0 to 1.0), risk_score (0.0 to 1.0)].
        """
        # Base confidence
        conf = 0.70
        if len(description) > 100:
            conf += 0.10
        if len(skills) >= 2:
            conf += 0.10
        if budget >= 1000.0:
            conf += 0.05

        confidence_score = round(min(1.0, conf), 2)

        # Risk score calculation
        risk = 0.20
        if budget > 10000.0 or budget == 0.0:
            risk += 0.20
        if len(description) < 50:
            risk += 0.15

        risk_score = round(min(1.0, max(0.05, risk)), 2)

        return confidence_score, risk_score


class OpportunityNormalizer:
    """Computes Profit, Priority, Difficulty, Risk, and Expected Value metrics for NormalizedOpportunity."""

    def __init__(self):
        self.quality_analyzer = LeadQualityAnalyzer()

    def normalize(self, opportunity: NormalizedOpportunity) -> NormalizedOpportunity:
        """Calculate and attach calculated metrics."""
        title = opportunity.title
        desc = opportunity.description
        budget = opportunity.budget
        skills = opportunity.skills

        # 1. Quality & Risk Scores
        conf, risk = self.quality_analyzer.analyze_quality(title, desc, budget, skills)
        opportunity.confidence_score = conf
        opportunity.risk_score = risk

        # 2. Calculated Profit Estimate (50% margin default)
        est_cost = round(budget * 0.45, 2)
        profit_score = round(max(0.0, budget - est_cost), 2)
        opportunity.profit_score = profit_score

        # 3. Composite Priority Score (0.0 - 100.0)
        budget_factor = min(40.0, (budget / 5000.0) * 40.0)
        conf_factor = conf * 30.0
        risk_penalty = risk * 20.0
        priority = round(max(5.0, min(100.0, 20.0 + budget_factor + conf_factor - risk_penalty)), 2)
        opportunity.priority_score = priority

        # 4. Normalized Metadata Calculation (Expected Value & Difficulty)
        difficulty = round(min(10.0, max(1.0, len(skills) * 1.5 + (budget / 1000.0) * 0.5)), 2)
        expected_value = round(profit_score * conf * (1.0 - risk), 2)

        opportunity.normalized_metadata.update({
            "calculated_difficulty": difficulty,
            "expected_value_usd": expected_value,
            "estimated_cost_usd": est_cost,
            "normalized_by": "AMMOS_Wave6_Normalizer"
        })

        logger.debug("Normalized opportunity metrics", title=title, priority=priority, expected_val=expected_value)
        return opportunity
