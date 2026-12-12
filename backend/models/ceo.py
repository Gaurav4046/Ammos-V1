"""
CEO Intelligence & Business Operating System ORM Models (Migration 00021)
Tables (10): executive_morning_briefs, business_knowledge_nodes, business_knowledge_edges,
financial_ledger_entries, company_health_audits, business_analytics_snapshots,
prediction_models, strategic_ceo_decisions, automation_command_logs, learning_intelligence_insights
"""

from datetime import datetime, timezone
from typing import Optional
from sqlalchemy import String, Float, Integer, Text, DateTime
from sqlalchemy.orm import Mapped, mapped_column
from backend.database import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class ExecutiveMorningBrief(Base):
    __tablename__ = "executive_morning_briefs"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    brief_date: Mapped[str] = mapped_column(String(32), nullable=False)
    executive_summary_json: Mapped[str] = mapped_column(Text, nullable=False)
    priority_list_json: Mapped[str] = mapped_column(Text, nullable=False)
    critical_alerts_json: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    growth_opportunities_json: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)


class BusinessKnowledgeNode(Base):
    __tablename__ = "business_knowledge_nodes"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    entity_type: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    entity_id: Mapped[str] = mapped_column(String(64), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    attributes_json: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)


class BusinessKnowledgeEdge(Base):
    __tablename__ = "business_knowledge_edges"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    source_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    target_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    relationship_type: Mapped[str] = mapped_column(String(64), nullable=False)
    weight: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)
    metadata_json: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)


class FinancialLedgerEntry(Base):
    __tablename__ = "financial_ledger_entries"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    transaction_type: Mapped[str] = mapped_column(String(32), default="INCOME", nullable=False)
    category: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    amount_usd: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    tax_gst_usd: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    net_amount_usd: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)


class CompanyHealthAudit(Base):
    __tablename__ = "company_health_audits"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    capacity_score: Mapped[float] = mapped_column(Float, default=85.0, nullable=False)
    utilization_score: Mapped[float] = mapped_column(Float, default=75.0, nullable=False)
    agent_risk_score: Mapped[float] = mapped_column(Float, default=0.1, nullable=False)
    delivery_risk_score: Mapped[float] = mapped_column(Float, default=0.1, nullable=False)
    revenue_risk_score: Mapped[float] = mapped_column(Float, default=0.1, nullable=False)
    overall_health_score: Mapped[float] = mapped_column(Float, default=92.0, nullable=False)
    details_json: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)


class BusinessAnalyticsSnapshot(Base):
    __tablename__ = "business_analytics_snapshots"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    metric_category: Mapped[str] = mapped_column(String(64), nullable=False)
    top_performing_json: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    low_performing_json: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    conversion_rates_json: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)


class PredictionModelRecord(Base):
    __tablename__ = "prediction_models"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    target_metric: Mapped[str] = mapped_column(String(64), nullable=False)
    period: Mapped[str] = mapped_column(String(32), default="NEXT_MONTH", nullable=False)
    predicted_value_usd: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    confidence_score: Mapped[float] = mapped_column(Float, default=0.85, nullable=False)
    rationale: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)


class StrategicCEODecision(Base):
    __tablename__ = "strategic_ceo_decisions"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    decision_type: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    recommendation: Mapped[str] = mapped_column(String(128), nullable=False)
    target: Mapped[str] = mapped_column(String(128), nullable=False)
    rationale: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="PROPOSED", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)


class AutomationCommandLog(Base):
    __tablename__ = "automation_command_logs"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    component: Mapped[str] = mapped_column(String(64), nullable=False)
    queue_depth: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    active_agents: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    error_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    warning_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    system_status: Mapped[str] = mapped_column(String(32), default="HEALTHY", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)


class LearningIntelligenceInsight(Base):
    __tablename__ = "learning_intelligence_insights"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    category: Mapped[str] = mapped_column(String(64), nullable=False)
    event_trigger: Mapped[str] = mapped_column(String(128), nullable=False)
    lesson_learned: Mapped[str] = mapped_column(Text, nullable=False)
    strategic_recommendations_json: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)