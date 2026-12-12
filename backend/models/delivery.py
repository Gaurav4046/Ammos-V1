"""
Autonomous Delivery Intelligence ORM Models (Migration 00020)
Tables (8): delivery_projects, work_packages, qa_audits, handover_packages,
change_requests, delivery_bugs, deployment_specs, delivery_learning_logs
"""

from datetime import datetime, timezone
from typing import Optional
from sqlalchemy import String, Float, Boolean, Integer, Text, DateTime
from sqlalchemy.orm import Mapped, mapped_column
from backend.database import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class DeliveryProject(Base):
    __tablename__ = "delivery_projects"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    opportunity_id: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    client_id: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    project_name: Mapped[str] = mapped_column(String(255), nullable=False)
    project_type: Mapped[str] = mapped_column(String(64), default="WEB_APP", nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="PLANNED", nullable=False, index=True)
    progress_percent: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    start_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
    target_completion_date: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    actual_completion_date: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)


class WorkPackage(Base):
    __tablename__ = "work_packages"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    project_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    epic_name: Mapped[str] = mapped_column(String(128), nullable=False)
    feature_name: Mapped[str] = mapped_column(String(128), nullable=False)
    task_title: Mapped[str] = mapped_column(String(255), nullable=False)
    acceptance_criteria: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    estimated_hours: Mapped[float] = mapped_column(Float, default=4.0, nullable=False)
    actual_hours: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    priority: Mapped[str] = mapped_column(String(32), default="MEDIUM", nullable=False)
    risk_level: Mapped[str] = mapped_column(String(32), default="LOW", nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="TODO", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)


class QAAudit(Base):
    __tablename__ = "qa_audits"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    project_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    code_quality_score: Mapped[float] = mapped_column(Float, default=90.0, nullable=False)
    architecture_score: Mapped[float] = mapped_column(Float, default=90.0, nullable=False)
    performance_score: Mapped[float] = mapped_column(Float, default=90.0, nullable=False)
    security_score: Mapped[float] = mapped_column(Float, default=90.0, nullable=False)
    doc_score: Mapped[float] = mapped_column(Float, default=90.0, nullable=False)
    composite_qa_score: Mapped[float] = mapped_column(Float, default=90.0, nullable=False)
    issues_detected_json: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(32), default="PASSED", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)


class HandoverPackage(Base):
    __tablename__ = "handover_packages"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    project_id: Mapped[str] = mapped_column(String(64), nullable=False)
    client_id: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    deliverables_json: Mapped[str] = mapped_column(Text, nullable=False)
    deployment_guide: Mapped[str] = mapped_column(Text, nullable=False)
    warranty_terms: Mapped[str] = mapped_column(Text, nullable=False)
    upsell_suggestions_json: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(32), default="PREPARED", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)


class ChangeRequest(Base):
    __tablename__ = "change_requests"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    project_id: Mapped[str] = mapped_column(String(64), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    requested_by: Mapped[str] = mapped_column(String(64), default="CLIENT", nullable=False)
    scope_impact: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    timeline_impact_days: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    cost_impact_usd: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="PENDING", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)


class DeliveryBug(Base):
    __tablename__ = "delivery_bugs"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    project_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    severity: Mapped[str] = mapped_column(String(32), default="MEDIUM", nullable=False)
    root_cause: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    fix_description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_regression: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="OPEN", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)


class DeploymentSpec(Base):
    __tablename__ = "deployment_specs"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    project_id: Mapped[str] = mapped_column(String(64), nullable=False)
    target_platform: Mapped[str] = mapped_column(String(64), default="VERCEL", nullable=False)
    free_option_json: Mapped[str] = mapped_column(Text, nullable=False)
    recommended_paid_option_json: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="GENERATED", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)


class DeliveryLearningLog(Base):
    __tablename__ = "delivery_learning_logs"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    project_id: Mapped[str] = mapped_column(String(64), nullable=False)
    estimated_hours: Mapped[float] = mapped_column(Float, nullable=False)
    actual_hours: Mapped[float] = mapped_column(Float, nullable=False)
    profit_usd: Mapped[float] = mapped_column(Float, nullable=False)
    client_satisfaction: Mapped[float] = mapped_column(Float, default=5.0, nullable=False)
    lessons_learned_json: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    reusable_components_json: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)