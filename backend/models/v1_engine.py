"""
AMMOS V1 Core Engine Persistence ORM Models (Migration 00023)
Tables (3): opportunity_scoring_configs, opportunity_decision_logs, agent_execution_records
Supports configurable Opportunity weights, learning outcomes, and multi-agent audit logs.
"""

from datetime import datetime, timezone
from typing import Optional
from sqlalchemy import String, Float, Boolean, Integer, Text, DateTime, JSON
from sqlalchemy.orm import Mapped, mapped_column
from backend.database import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class OpportunityScoringConfig(Base):
    """Configurable weighted scoring rules for Opportunity Intelligence Engine."""
    __tablename__ = "opportunity_scoring_configs"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default="default_v1")
    weight_technical_capability: Mapped[float] = mapped_column(Float, default=0.25, nullable=False)
    weight_profitability: Mapped[float] = mapped_column(Float, default=0.20, nullable=False)
    weight_feasibility: Mapped[float] = mapped_column(Float, default=0.20, nullable=False)
    weight_client_reliability: Mapped[float] = mapped_column(Float, default=0.15, nullable=False)
    weight_time_deadline: Mapped[float] = mapped_column(Float, default=0.10, nullable=False)
    weight_strategic_value: Mapped[float] = mapped_column(Float, default=0.10, nullable=False)
    accept_threshold: Mapped[float] = mapped_column(Float, default=75.0, nullable=False)
    manual_review_threshold: Mapped[float] = mapped_column(Float, default=50.0, nullable=False)
    updated_by: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow)


class OpportunityDecisionLog(Base):
    """Persistent Opportunity evaluation, AI reasoning, human decision, and feedback outcomes."""
    __tablename__ = "opportunity_decision_logs"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    opportunity_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    source: Mapped[str] = mapped_column(String(64), nullable=False)
    source_url: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    budget_usd: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    estimated_effort_hours: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    actual_effort_hours: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    actual_profit_usd: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    composite_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False, index=True)
    decision: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    human_decision: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    human_decided_by: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    outcome_status: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    score_breakdown_json: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    ai_intelligence_json: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    explanation: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow)


class AgentExecutionRecord(Base):
    """Persistent multi-agent pipeline execution, retries, approvals, and audit trail."""
    __tablename__ = "agent_execution_records"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    opportunity_id: Mapped[Optional[str]] = mapped_column(String(64), nullable=True, index=True)
    workflow_run_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    agent_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    agent_role: Mapped[str] = mapped_column(String(64), nullable=False)
    stage_order: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="PENDING", nullable=False, index=True)
    attempts: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    requires_human_approval: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    human_approved: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)
    approved_by: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    input_payload_json: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    output_payload_json: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)