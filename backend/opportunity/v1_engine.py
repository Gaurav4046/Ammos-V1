"""
AMMOS V1 — Opportunity Intelligence Engine (Phase 5 Core Module)
Implements:
A. Policy-respecting Opportunity Discovery (Public APIs, RSS feeds, Manual submissions)
B. Standardized Normalization Schema
C. Ollama AI Requirement & Risk Extraction
D. Configurable Weighted Scoring (25% Capability, 20% Profitability, 20% Feasibility,
   15% Client Reliability, 10% Time/Deadline, 10% Strategic Value)
E. Hard-Rejection Decision Engine (ACCEPT_CANDIDATE, REJECT, MANUAL_REVIEW)
F. Persistent Historical Learning & Feedback Calibration
"""

import json
import re
import uuid
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser

import httpx
import structlog
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.config import settings
from backend.core.ai_router import ai_router
from backend.marketplace.registry import connector_registry
from backend.marketplace.anti_bot import anti_bot_engine
from backend.models.v1_engine import OpportunityDecisionLog, OpportunityScoringConfig
from backend.opportunity.capability_decomposer import CapabilityAvailability, capability_decomposer

logger = structlog.get_logger("ammos.v1_opportunity_engine")


class V1DecisionClass(str, Enum):
    ACCEPT_CANDIDATE = "ACCEPT_CANDIDATE"
    REJECT = "REJECT"
    MANUAL_REVIEW = "MANUAL_REVIEW"


class V1ScoringWeights(BaseModel):
    technical_capability: float = Field(default=0.25, ge=0.0, le=1.0)
    expected_profitability: float = Field(default=0.20, ge=0.0, le=1.0)
    feasibility: float = Field(default=0.20, ge=0.0, le=1.0)
    client_reliability: float = Field(default=0.15, ge=0.0, le=1.0)
    time_and_deadline: float = Field(default=0.10, ge=0.0, le=1.0)
    strategic_business_value: float = Field(default=0.10, ge=0.0, le=1.0)
    accept_threshold: float = Field(default=75.0, ge=0.0, le=100.0)
    manual_review_threshold: float = Field(default=50.0, ge=0.0, le=100.0)

    def validate_sum(self) -> None:
        total = (
            self.technical_capability
            + self.expected_profitability
            + self.feasibility
            + self.client_reliability
            + self.time_and_deadline
            + self.strategic_business_value
        )
        if abs(total - 1.0) > 0.01:
            raise ValueError(f"Scoring weights must sum to 1.0 (got {round(total, 4)}).")


class V1NormalizedOpportunity(BaseModel):
    """Phase 5B Standardized Opportunity Data Model."""

    opportunity_id: str = Field(default_factory=lambda: f"opp_v1_{uuid.uuid4().hex[:10]}")
    title: str
    source: str = "USER_SUBMITTED"
    client_info: Dict[str, Any] = Field(default_factory=dict)
    description: str = ""
    required_skills: List[str] = Field(default_factory=list)
    budget_usd: float = 0.0
    deadline: Optional[str] = None
    estimated_effort_hours: float = 8.0
    competition_info: Dict[str, Any] = Field(default_factory=dict)
    source_url: Optional[str] = None
    category: str = "GENERAL"
    compliance_flagged: bool = False
    discovery_timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class V1AIExtraction(BaseModel):
    """Phase 5C AI Intelligence Extraction Output."""

    actual_requirements: List[str] = Field(default_factory=list)
    technical_complexity: str = "MEDIUM"
    required_capabilities: List[str] = Field(default_factory=list)
    missing_resources: List[str] = Field(default_factory=list)
    expected_delivery_effort_hours: float = 8.0
    potential_business_value: str = "MEDIUM"
    risks_and_uncertainties: List[str] = Field(default_factory=list)
    ai_driver: str = "ollama"
    raw_reasoning: str = ""


class V1EvaluationResult(BaseModel):
    """Phase 5D & 5E Complete Scoring, Decision & Explanation Output."""

    decision_log_id: str
    opportunity: V1NormalizedOpportunity
    ai_intelligence: V1AIExtraction
    weights_used: V1ScoringWeights
    dimension_scores: Dict[str, float]
    evidence: Dict[str, str]
    historical_calibration: Dict[str, Any]
    composite_score: float
    decision: V1DecisionClass
    hard_rejection_reasons: List[str] = Field(default_factory=list)
    explanation: str
    expected_cost_usd: float
    expected_profit_usd: float
    created_at: str


FORBIDDEN_COMPLIANCE_KEYWORDS = [
    "bypass captcha",
    "hack",
    "ddos",
    "credential stuffing",
    "phishing",
    "scrape private",
    "malware",
    "steal data",
]


async def check_robots_policy(url: Optional[str]) -> bool:
    """Respect site robots.txt before fetching external URLs."""
    if not url:
        return True
    parsed = urlparse(url)
    if not parsed.scheme.startswith("http") or not parsed.netloc:
        return True
    robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"
    try:
        async with httpx.AsyncClient(timeout=3.0) as client:
            resp = await client.get(robots_url, headers={"User-Agent": "AMMOS-Bot/1.0"})
            if resp.status_code == 200:
                rp = RobotFileParser()
                rp.parse(resp.text.splitlines())
                return rp.can_fetch("AMMOS-Bot", url)
    except Exception:
        return True
    return True


def _extract_json_block(raw_text: str) -> Optional[Dict[str, Any]]:
    if not raw_text:
        return None
    try:
        return json.loads(raw_text)
    except Exception:
        pass
    match = re.search(r"\{[\s\S]*\}", raw_text)
    if match:
        try:
            return json.loads(match.group(0))
        except Exception:
            return None
    return None


def _parse_deadline_hours(deadline_iso: Optional[str]) -> Optional[float]:
    if not deadline_iso:
        return None
    try:
        dt = datetime.fromisoformat(deadline_iso.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        delta = (dt - datetime.now(timezone.utc)).total_seconds() / 3600.0
        return round(delta, 2)
    except Exception:
        return None


class V1OpportunityIntelligenceEngine:
    """Core V1 Opportunity Discovery, Normalization, AI Extraction, Weighted Scoring, and Feedback Engine."""

    APPROVED_PUBLIC_SOURCES = {"remoteok", "reddit", "rss_feed"}

    async def get_weights(self, db: Optional[AsyncSession] = None) -> V1ScoringWeights:
        if db:
            row = (
                await db.execute(select(OpportunityScoringConfig).where(OpportunityScoringConfig.id == "default_v1"))
            ).scalar_one_or_none()
            if row:
                return V1ScoringWeights(
                    technical_capability=row.weight_technical_capability,
                    expected_profitability=row.weight_profitability,
                    feasibility=row.weight_feasibility,
                    client_reliability=row.weight_client_reliability,
                    time_and_deadline=row.weight_time_deadline,
                    strategic_business_value=row.weight_strategic_value,
                    accept_threshold=row.accept_threshold,
                    manual_review_threshold=row.manual_review_threshold,
                )
        return V1ScoringWeights()

    async def update_weights(
        self, new_weights: V1ScoringWeights, actor_email: str, db: Optional[AsyncSession] = None
    ) -> V1ScoringWeights:
        new_weights.validate_sum()
        if db:
            row = (
                await db.execute(select(OpportunityScoringConfig).where(OpportunityScoringConfig.id == "default_v1"))
            ).scalar_one_or_none()
            if not row:
                row = OpportunityScoringConfig(id="default_v1")
                db.add(row)
            row.weight_technical_capability = new_weights.technical_capability
            row.weight_profitability = new_weights.expected_profitability
            row.weight_feasibility = new_weights.feasibility
            row.weight_client_reliability = new_weights.client_reliability
            row.weight_time_deadline = new_weights.time_and_deadline
            row.weight_strategic_value = new_weights.strategic_business_value
            row.accept_threshold = new_weights.accept_threshold
            row.manual_review_threshold = new_weights.manual_review_threshold
            row.updated_by = actor_email
            await db.flush()
        return new_weights

    async def discover_from_approved_sources(
        self, sources: Optional[List[str]] = None, limit_per_source: int = 5
    ) -> List[V1NormalizedOpportunity]:
        """Discover and normalize opportunities strictly from approved public APIs & RSS feeds."""
        selected = [s for s in (sources or sorted(self.APPROVED_PUBLIC_SOURCES)) if s in self.APPROVED_PUBLIC_SOURCES]
        discovered: List[V1NormalizedOpportunity] = []

        for cid in selected:
            connector = connector_registry.get_connector(cid)
            if not connector:
                continue
            raw_items = await connector.fetch_opportunities()
            for item in raw_items[:limit_per_source]:
                src_url = (item.raw_metadata or {}).get("url")
                if src_url:
                    allowed = await check_robots_policy(src_url)
                    if not allowed:
                        continue
                    domain = await anti_bot_engine.acquire_politeness_slot(src_url)
                    anti_bot_engine.release_politeness_slot(domain)

                discovered.append(
                    V1NormalizedOpportunity(
                        opportunity_id=item.id,
                        title=item.title,
                        source=f"{item.source}:{item.provider}",
                        client_info={"provider": item.provider},
                        description=item.description,
                        required_skills=list(item.skills or []),
                        budget_usd=float(item.budget or 0.0),
                        deadline=item.deadline,
                        estimated_effort_hours=max(2.0, min(80.0, float(item.budget or 500.0) / 80.0)),
                        competition_info={"source_fetched_live": bool((item.normalized_metadata or {}).get("fetched_live", False))},
                        source_url=src_url,
                        category=item.category,
                        discovery_timestamp=item.discovery_time,
                    )
                )
        return discovered

    async def extract_intelligence_with_ai(self, opp: V1NormalizedOpportunity) -> V1AIExtraction:
        """Use Ollama AI Router + capability decomposition to extract requirements, risks, and effort."""
        decomp = capability_decomposer.decompose(
            title=opp.title,
            description=opp.description,
            required_skills=opp.required_skills,
            category=opp.category,
        )
        decomp_caps = [c.name for c in decomp.capabilities]
        missing_caps = [
            c.name
            for c in decomp.capabilities
            if c.availability not in (CapabilityAvailability.ALREADY_EXISTS, CapabilityAvailability.AI_PERFORMABLE)
        ]
        default_effort = round(max(1.0, decomp.total_human_hours + decomp.total_ai_hours), 2)

        prompt = (
            "Analyze this business/engineering opportunity and respond ONLY with a JSON object containing keys: "
            "actual_requirements (list of strings), technical_complexity (LOW|MEDIUM|HIGH), "
            "required_capabilities (list of strings), missing_resources (list of strings), "
            "expected_delivery_effort_hours (number), potential_business_value (LOW|MEDIUM|HIGH), "
            "risks_and_uncertainties (list of strings).\n\n"
            f"Title: {opp.title}\nBudget USD: {opp.budget_usd}\nSkills: {opp.required_skills}\n"
            f"Description: {opp.description[:1000]}"
        )
        provider = ai_router.get_provider()
        raw_ai = await provider.generate_text(
            prompt=prompt,
            system_prompt="You are the AMMOS V1 Opportunity Intelligence Analyst. Return valid JSON only.",
            timeout=max(90.0, float(settings.OLLAMA_TIMEOUT_SECONDS)),
            max_tokens=int(settings.OLLAMA_MAX_TOKENS),
        )
        parsed = _extract_json_block(raw_ai)
        used_fallback = raw_ai.startswith("[OFFLINE_FALLBACK]") or parsed is None

        if parsed:
            return V1AIExtraction(
                actual_requirements=[str(x) for x in (parsed.get("actual_requirements") or [opp.title])],
                technical_complexity=str(parsed.get("technical_complexity") or "MEDIUM").upper(),
                required_capabilities=[str(x) for x in (parsed.get("required_capabilities") or decomp_caps)],
                missing_resources=[str(x) for x in (parsed.get("missing_resources") or missing_caps)],
                expected_delivery_effort_hours=float(parsed.get("expected_delivery_effort_hours") or opp.estimated_effort_hours or default_effort),
                potential_business_value=str(parsed.get("potential_business_value") or ("HIGH" if opp.budget_usd >= 2000 else "MEDIUM")).upper(),
                risks_and_uncertainties=[str(x) for x in (parsed.get("risks_and_uncertainties") or ["Scope verification required before kickoff"])],
                ai_driver="ollama_live" if not used_fallback else "heuristic_fallback",
                raw_reasoning=raw_ai[:1200],
            )

        return V1AIExtraction(
            actual_requirements=[line.strip() for line in opp.description.split(".") if line.strip()][:4] or [opp.title],
            technical_complexity="HIGH" if len(opp.required_skills) >= 5 else ("MEDIUM" if opp.budget_usd >= 500 else "LOW"),
            required_capabilities=decomp_caps,
            missing_resources=missing_caps,
            expected_delivery_effort_hours=opp.estimated_effort_hours or default_effort,
            potential_business_value="HIGH" if opp.budget_usd >= 2500 else "MEDIUM",
            risks_and_uncertainties=[
                "Ollama structured JSON unavailable; derived via CapabilityDecomposer deterministic rules"
            ],
            ai_driver="capability_decomposer_fallback",
            raw_reasoning=raw_ai[:600],
        )

    async def get_historical_calibration(
        self, source: str, db: Optional[AsyncSession] = None
    ) -> Dict[str, Any]:
        """Query past OpportunityDecisionLog outcomes to calibrate effort & approval expectations."""
        if not db:
            return {"sample_size": 0, "effort_multiplier": 1.0, "historical_approval_rate": None}

        rows = (
            await db.execute(
                select(OpportunityDecisionLog).where(OpportunityDecisionLog.source == source)
            )
        ).scalars().all()
        if not rows:
            return {"sample_size": 0, "effort_multiplier": 1.0, "historical_approval_rate": None}

        effort_ratios = [
            (r.actual_effort_hours / r.estimated_effort_hours)
            for r in rows
            if r.actual_effort_hours and r.estimated_effort_hours > 0
        ]
        human_decisions = [r for r in rows if r.human_decision is not None]
        approved = sum(1 for r in human_decisions if r.human_decision == "APPROVED")
        approval_rate = round(approved / len(human_decisions), 3) if human_decisions else None
        effort_multiplier = round(sum(effort_ratios) / len(effort_ratios), 3) if effort_ratios else 1.0
        return {
            "sample_size": len(rows),
            "effort_multiplier": max(0.5, min(2.5, effort_multiplier)),
            "historical_approval_rate": approval_rate,
        }

    async def evaluate_opportunity(
        self,
        opp: V1NormalizedOpportunity,
        db: Optional[AsyncSession] = None,
        human_hourly_rate: float = 35.0,
    ) -> V1EvaluationResult:
        """Execute full Phase 5 pipeline: AI extraction -> Calibration -> Weighted Scoring -> Hard Rules -> Persist."""
        weights = await self.get_weights(db)
        ai_intel = await self.extract_intelligence_with_ai(opp)
        calibration = await self.get_historical_calibration(opp.source, db)

        decomp = capability_decomposer.decompose(
            title=opp.title,
            description=opp.description,
            required_skills=opp.required_skills,
            category=opp.category,
            human_hourly_rate=human_hourly_rate,
        )

        # Apply empirical effort calibration from historical project completions
        calibrated_effort = round(
            max(1.0, ai_intel.expected_delivery_effort_hours * calibration["effort_multiplier"]), 2
        )
        expected_cost = round(max(5.0, decomp.total_internal_cost_usd), 2)
        expected_profit = round(opp.budget_usd - expected_cost, 2)
        margin_pct = (expected_profit / opp.budget_usd * 100.0) if opp.budget_usd > 0 else -100.0

        # Dimension 1: Technical capability (0-100)
        cap_count = max(1, len(decomp.capabilities))
        missing_count = decomp.capabilities_missing_count
        tech_score = max(0.0, round(100.0 - (missing_count / cap_count) * 70.0, 2))

        # Dimension 2: Expected profitability (0-100)
        if expected_profit <= 0:
            profit_score = 0.0
        else:
            profit_score = min(100.0, round(max(10.0, margin_pct), 2))

        # Dimension 3: Feasibility (0-100, calibrated by historical approval rate when present)
        feasibility_score = round(min(100.0, max(15.0, decomp.overall_automation_pct * 0.7 + 30.0)), 2)
        if calibration["historical_approval_rate"] is not None:
            feasibility_score = round((feasibility_score * 0.7) + (calibration["historical_approval_rate"] * 100.0 * 0.3), 2)

        # Dimension 4: Client reliability (0-100)
        has_client_meta = bool(opp.client_info and (opp.client_info.get("verified") or opp.client_info.get("provider")))
        reliability_score = 80.0 if opp.client_info.get("verified") else (72.0 if has_client_meta and opp.budget_usd > 0 else 55.0)
        if opp.client_info.get("rating"):
            reliability_score = min(100.0, float(opp.client_info["rating"]) * 20.0)

        # Dimension 5: Time & deadline (0-100)
        hours_remaining = _parse_deadline_hours(opp.deadline)
        if hours_remaining is None:
            time_score = 78.0
        elif hours_remaining < calibrated_effort * 0.5:
            time_score = 0.0
        elif hours_remaining < calibrated_effort:
            time_score = 35.0
        else:
            time_score = min(100.0, round(60.0 + min(40.0, (hours_remaining - calibrated_effort) * 2.0), 2))

        # Dimension 6: Strategic business value (0-100)
        strategic_score = 85.0 if ai_intel.potential_business_value == "HIGH" else (65.0 if ai_intel.potential_business_value == "MEDIUM" else 40.0)

        dimension_scores = {
            "technical_capability": tech_score,
            "expected_profitability": profit_score,
            "feasibility": feasibility_score,
            "client_reliability": reliability_score,
            "time_and_deadline": time_score,
            "strategic_business_value": strategic_score,
        }
        evidence = {
            "technical_capability": f"{cap_count - missing_count}/{cap_count} required capabilities available ({missing_count} missing).",
            "expected_profitability": f"Budget ${opp.budget_usd:.2f} - Estimated Cost ${expected_cost:.2f} = Profit ${expected_profit:.2f} ({margin_pct:.1f}% margin).",
            "feasibility": f"AI automation {decomp.overall_automation_pct:.1f}%, calibrated effort {calibrated_effort}h (multiplier {calibration['effort_multiplier']}x).",
            "client_reliability": f"Source={opp.source}, verified={bool(opp.client_info.get('verified', False))}.",
            "time_and_deadline": f"Deadline remaining={hours_remaining}h vs calibrated effort={calibrated_effort}h." if hours_remaining is not None else "Flexible / no hard deadline specified.",
            "strategic_business_value": f"AI assessed business value: {ai_intel.potential_business_value}.",
        }

        composite_score = round(
            tech_score * weights.technical_capability
            + profit_score * weights.expected_profitability
            + feasibility_score * weights.feasibility
            + reliability_score * weights.client_reliability
            + time_score * weights.time_and_deadline
            + strategic_score * weights.strategic_business_value,
            2,
        )

        # Phase 5E Hard Rejection Rules
        hard_rejections: List[str] = []
        text_blob = f"{opp.title} {opp.description}".lower()
        matched_forbidden = [kw for kw in FORBIDDEN_COMPLIANCE_KEYWORDS if kw in text_blob]
        if opp.compliance_flagged or matched_forbidden:
            hard_rejections.append(f"Unacceptable security/compliance risk detected: {matched_forbidden or ['policy_flag']}")
        if expected_profit <= 0 or opp.budget_usd <= 0:
            hard_rejections.append(f"Negative or zero expected profitability (${expected_profit:.2f}).")
        if hours_remaining is not None and hours_remaining < calibrated_effort * 0.5:
            hard_rejections.append(f"Impossible deadline ({hours_remaining}h left < minimum feasible {calibrated_effort * 0.5:.1f}h).")
        if missing_count >= cap_count and cap_count > 0:
            hard_rejections.append(f"All mandatory capabilities missing: {ai_intel.missing_resources or [c.name for c in decomp.capabilities]}")

        if hard_rejections:
            decision = V1DecisionClass.REJECT
            explanation = (
                f"REJECTED by hard-rule policy ({composite_score}/100): " + " | ".join(hard_rejections)
            )
        elif composite_score >= weights.accept_threshold:
            decision = V1DecisionClass.ACCEPT_CANDIDATE
            explanation = (
                f"ACCEPT_CANDIDATE ({composite_score}/100 >= {weights.accept_threshold}): "
                f"Projected profit ${expected_profit:.2f}, AI driver={ai_intel.ai_driver}, "
                f"requirements={ai_intel.actual_requirements[:2]}."
            )
        elif composite_score >= weights.manual_review_threshold:
            decision = V1DecisionClass.MANUAL_REVIEW
            explanation = (
                f"MANUAL_REVIEW ({composite_score}/100): Borderline score or missing resources {ai_intel.missing_resources}. "
                f"Requires human operator sign-off."
            )
        else:
            decision = V1DecisionClass.REJECT
            explanation = (
                f"REJECT ({composite_score}/100 < {weights.manual_review_threshold}): Insufficient strategic/commercial score."
            )

        log_id = f"dec_v1_{uuid.uuid4().hex[:12]}"
        if db:
            db_row = OpportunityDecisionLog(
                id=log_id,
                opportunity_id=opp.opportunity_id,
                title=opp.title,
                source=opp.source,
                source_url=opp.source_url,
                budget_usd=opp.budget_usd,
                estimated_effort_hours=calibrated_effort,
                composite_score=composite_score,
                decision=decision.value,
                score_breakdown_json={"dimensions": dimension_scores, "evidence": evidence, "hard_rejections": hard_rejections},
                ai_intelligence_json=ai_intel.model_dump(),
                explanation=explanation,
            )
            db.add(db_row)
            await db.flush()

        return V1EvaluationResult(
            decision_log_id=log_id,
            opportunity=opp,
            ai_intelligence=ai_intel,
            weights_used=weights,
            dimension_scores=dimension_scores,
            evidence=evidence,
            historical_calibration=calibration,
            composite_score=composite_score,
            decision=decision,
            hard_rejection_reasons=hard_rejections,
            explanation=explanation,
            expected_cost_usd=expected_cost,
            expected_profit_usd=expected_profit,
            created_at=datetime.now(timezone.utc).isoformat(),
        )

    async def record_feedback(
        self,
        opportunity_id: str,
        human_decision: str,
        actor_email: str,
        actual_effort_hours: Optional[float] = None,
        actual_profit_usd: Optional[float] = None,
        outcome_status: Optional[str] = None,
        db: Optional[AsyncSession] = None,
    ) -> Dict[str, Any]:
        """Persist human decision and actual outcomes for future scoring calibration."""
        if not db:
            raise ValueError("Database session is required to record persistent learning feedback.")
        row = (
            await db.execute(
                select(OpportunityDecisionLog).where(OpportunityDecisionLog.opportunity_id == opportunity_id)
            )
        ).scalar_one_or_none()
        if not row:
            raise ValueError(f"Opportunity evaluation for '{opportunity_id}' not found.")

        row.human_decision = human_decision.upper()
        row.human_decided_by = actor_email
        if actual_effort_hours is not None:
            row.actual_effort_hours = actual_effort_hours
        if actual_profit_usd is not None:
            row.actual_profit_usd = actual_profit_usd
        if outcome_status is not None:
            row.outcome_status = outcome_status.upper()
        await db.flush()

        return {
            "status": "RECORDED",
            "opportunity_id": opportunity_id,
            "decision_log_id": row.id,
            "human_decision": row.human_decision,
            "actual_effort_hours": row.actual_effort_hours,
            "actual_profit_usd": row.actual_profit_usd,
            "outcome_status": row.outcome_status,
        }


v1_opportunity_engine = V1OpportunityIntelligenceEngine()