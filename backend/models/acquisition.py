"""
Client Acquisition Intelligence ORM Models (Migration 00019)
Tables (7): market_intelligence_reports, client_psychology_profiles, opportunity_scores_v2,
competitor_pricing_analyses, outreach_strategies, win_predictions, acquisition_learning_logs
"""

from datetime import datetime, timezone
from typing import Optional
from sqlalchemy import String, Float, Text, DateTime
from sqlalchemy.orm import Mapped, mapped_column
from backend.database import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class MarketIntelligenceReport(Base):
    __tablename__ = "market_intelligence_reports"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    category: Mapped[str] = mapped_column(String(128), nullable=False)
    demand_score: Mapped[float] = mapped_column(Float, default=50.0, nullable=False)
    rate_benchmark_hourly: Mapped[float] = mapped_column(Float, default=75.0, nullable=False)
    rate_benchmark_fixed: Mapped[float] = mapped_column(Float, default=3500.0, nullable=False)
    remote_hiring_trend: Mapped[str] = mapped_column(String(64), default="STABLE")
    top_countries_json: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    seasonality_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)


class ClientPsychologyProfile(Base):
    __tablename__ = "client_psychology_profiles"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    client_id: Mapped[str] = mapped_column(String(64), nullable=False)
    persona_type: Mapped[str] = mapped_column(String(64), default="STARTUP_FOUNDER", nullable=False)
    communication_style: Mapped[str] = mapped_column(String(64), default="DIRECT_ROI", nullable=False)
    trust_strategy: Mapped[str] = mapped_column(String(128), nullable=False)
    pricing_sensitivity: Mapped[str] = mapped_column(String(32), default="MODERATE", nullable=False)
    decision_style: Mapped[str] = mapped_column(String(64), default="ANALYTICAL", nullable=False)
    risk_tolerance: Mapped[float] = mapped_column(Float, default=0.5, nullable=False)
    urgency_level: Mapped[str] = mapped_column(String(32), default="MEDIUM", nullable=False)
    recommendations_json: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)


class OpportunityScoreV2(Base):
    __tablename__ = "opportunity_scores_v2"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    opportunity_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    win_probability: Mapped[float] = mapped_column(Float, default=0.5, nullable=False)
    profit_score: Mapped[float] = mapped_column(Float, default=50.0, nullable=False)
    risk_score: Mapped[float] = mapped_column(Float, default=0.2, nullable=False)
    competition_score: Mapped[float] = mapped_column(Float, default=50.0, nullable=False)
    urgency_score: Mapped[float] = mapped_column(Float, default=50.0, nullable=False)
    relationship_value: Mapped[float] = mapped_column(Float, default=50.0, nullable=False)
    portfolio_value: Mapped[float] = mapped_column(Float, default=50.0, nullable=False)
    learning_value: Mapped[float] = mapped_column(Float, default=50.0, nullable=False)
    future_revenue: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    maintenance_potential: Mapped[float] = mapped_column(Float, default=50.0, nullable=False)
    upsell_potential: Mapped[float] = mapped_column(Float, default=50.0, nullable=False)
    referral_potential: Mapped[float] = mapped_column(Float, default=50.0, nullable=False)
    strategic_importance: Mapped[float] = mapped_column(Float, default=50.0, nullable=False)
    final_priority_score: Mapped[float] = mapped_column(Float, default=50.0, nullable=False, index=True)
    score_explanations_json: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)


class CompetitorPricingAnalysis(Base):
    __tablename__ = "competitor_pricing_analyses"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    opportunity_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    market_average_price: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    competitor_min_price: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    competitor_max_price: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    recommended_bid: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    min_profitable_bid: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    max_acceptable_bid: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    pricing_confidence: Mapped[float] = mapped_column(Float, default=0.8, nullable=False)
    rationale: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)


class OutreachStrategy(Base):
    __tablename__ = "outreach_strategies"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    client_id: Mapped[Optional[str]] = mapped_column(String(64), nullable=True, index=True)
    opportunity_id: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    channel: Mapped[str] = mapped_column(String(32), default="EMAIL", nullable=False)
    subject: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    message_body: Mapped[str] = mapped_column(Text, nullable=False)
    rationale: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="GENERATED", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)


class WinPrediction(Base):
    __tablename__ = "win_predictions"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    opportunity_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    win_chance: Mapped[float] = mapped_column(Float, default=0.5, nullable=False)
    negotiation_chance: Mapped[float] = mapped_column(Float, default=0.3, nullable=False)
    rejection_chance: Mapped[float] = mapped_column(Float, default=0.2, nullable=False)
    ghosting_chance: Mapped[float] = mapped_column(Float, default=0.1, nullable=False)
    upsell_chance: Mapped[float] = mapped_column(Float, default=0.4, nullable=False)
    maintenance_chance: Mapped[float] = mapped_column(Float, default=0.5, nullable=False)
    rationale: Mapped[str] = mapped_column(Text, nullable=False)
    suggestions_json: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)


class AcquisitionLearningLog(Base):
    __tablename__ = "acquisition_learning_logs"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    deal_id: Mapped[str] = mapped_column(String(64), nullable=False)
    client_id: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    outcome: Mapped[str] = mapped_column(String(32), nullable=False)
    original_pricing: Mapped[float] = mapped_column(Float, nullable=False)
    actual_pricing: Mapped[float] = mapped_column(Float, nullable=False)
    lessons_learned_json: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    strategic_recommendations_json: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)