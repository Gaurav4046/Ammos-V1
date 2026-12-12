"""
YDB AI Agency OS — Module 1 to Capability Decision Engine ORM Models
Version: 2.1 (COMPLETE AGENCY OS MODEL SUITE WITH CDE)
Tables: agency_opportunities, agency_requirement_analyses, agency_proposals, agency_deliverables, agency_quality_reviews, agency_human_approvals, agency_upload_packages, agency_client_communications, agency_portfolio_items, agency_learning_logs, agency_growth_suggestions, agency_capability_evaluations
"""

import uuid
from datetime import datetime
from typing import Optional
from sqlalchemy import String, Boolean, DateTime, ForeignKey, Text, Integer, Float, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Uuid
from backend.database import Base


class AgencyOpportunity(Base):
    """Table R001: agency_opportunities — Business Opportunity Record"""
    __tablename__ = "agency_opportunities"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    source_platform: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    client_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    budget: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    deadline: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    category: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    required_skills: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    country: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    language: Mapped[str] = mapped_column(String(50), default="English", nullable=False)
    difficulty: Mapped[str] = mapped_column(String(50), default="MEDIUM", nullable=False)
    estimated_profit: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    competition: Mapped[str] = mapped_column(String(50), default="MEDIUM", nullable=False)
    success_probability: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    
    opportunity_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False, index=True)
    quality_status: Mapped[str] = mapped_column(String(50), default="HIGH_QUALITY", nullable=False, index=True)
    raw_data: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    deleted_by: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid(as_uuid=True), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    created_by: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid(as_uuid=True), nullable=True)
    updated_by: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid(as_uuid=True), nullable=True)
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)

    requirement_analysis = relationship("AgencyRequirementAnalysis", back_populates="opportunity", uselist=False, cascade="all, delete-orphan")
    proposals = relationship("AgencyProposal", back_populates="opportunity", cascade="all, delete-orphan")
    capability_evaluations = relationship("AgencyCapabilityEvaluation", back_populates="opportunity", cascade="all, delete-orphan")


class AgencyRequirementAnalysis(Base):
    """Table R002: agency_requirement_analyses — Module 2 Requirement Intelligence Report"""
    __tablename__ = "agency_requirement_analyses"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    opportunity_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("agency_opportunities.id", ondelete="CASCADE"), unique=True, nullable=False, index=True)
    
    executive_summary: Mapped[str] = mapped_column(Text, nullable=False)
    project_scope: Mapped[str] = mapped_column(Text, nullable=False)
    deliverables: Mapped[dict] = mapped_column(JSON, nullable=False)
    required_technologies: Mapped[dict] = mapped_column(JSON, nullable=False)
    estimated_timeline: Mapped[str] = mapped_column(String(100), nullable=False)
    estimated_cost: Mapped[float] = mapped_column(Float, nullable=False)
    business_risks: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    missing_information: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    client_questions: Mapped[dict] = mapped_column(JSON, nullable=False)

    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    deleted_by: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid(as_uuid=True), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    created_by: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid(as_uuid=True), nullable=True)
    updated_by: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid(as_uuid=True), nullable=True)

    opportunity = relationship("AgencyOpportunity", back_populates="requirement_analysis")


class AgencyProposal(Base):
    """Table R003: agency_proposals — Module 3 Human-Like Proposal Record"""
    __tablename__ = "agency_proposals"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    opportunity_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("agency_opportunities.id", ondelete="CASCADE"), nullable=False, index=True)
    
    proposal_text: Mapped[str] = mapped_column(Text, nullable=False)
    proposed_price: Mapped[float] = mapped_column(Float, nullable=False)
    proposed_timeline: Mapped[str] = mapped_column(String(100), nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="PENDING_APPROVAL", nullable=False, index=True)
    telegram_message_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    deleted_by: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid(as_uuid=True), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    created_by: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid(as_uuid=True), nullable=True)
    updated_by: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid(as_uuid=True), nullable=True)

    opportunity = relationship("AgencyOpportunity", back_populates="proposals")
    deliverables = relationship("AgencyDeliverable", back_populates="proposal", cascade="all, delete-orphan")


class AgencyDeliverable(Base):
    """Table R004: agency_deliverables — Module 4 Execution Intelligence Deliverable Record"""
    __tablename__ = "agency_deliverables"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    proposal_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("agency_proposals.id", ondelete="CASCADE"), nullable=False, index=True)
    
    deliverable_type: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    content_payload: Mapped[dict] = mapped_column(JSON, nullable=False)
    file_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    quality_score: Mapped[float] = mapped_column(Float, default=85.0, nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="GENERATED", nullable=False, index=True)

    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    deleted_by: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid(as_uuid=True), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    created_by: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid(as_uuid=True), nullable=True)
    updated_by: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid(as_uuid=True), nullable=True)

    proposal = relationship("AgencyProposal", back_populates="deliverables")
    quality_reviews = relationship("AgencyQualityReview", back_populates="deliverable", cascade="all, delete-orphan")


class AgencyQualityReview(Base):
    """Table R005: agency_quality_reviews — Module 5 Quality Intelligence Review Record"""
    __tablename__ = "agency_quality_reviews"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    deliverable_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("agency_deliverables.id", ondelete="CASCADE"), nullable=False, index=True)
    
    grammar_score: Mapped[float] = mapped_column(Float, default=90.0, nullable=False)
    design_score: Mapped[float] = mapped_column(Float, default=85.0, nullable=False)
    performance_score: Mapped[float] = mapped_column(Float, default=88.0, nullable=False)
    seo_score: Mapped[float] = mapped_column(Float, default=82.0, nullable=False)
    brand_score: Mapped[float] = mapped_column(Float, default=90.0, nullable=False)
    security_score: Mapped[float] = mapped_column(Float, default=95.0, nullable=False)
    logic_score: Mapped[float] = mapped_column(Float, default=88.0, nullable=False)
    
    overall_quality_score: Mapped[float] = mapped_column(Float, default=88.0, nullable=False, index=True)
    improvements_made: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    status: Mapped[str] = mapped_column(String(50), default="PASSED", nullable=False, index=True)

    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    deleted_by: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid(as_uuid=True), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    created_by: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid(as_uuid=True), nullable=True)
    updated_by: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid(as_uuid=True), nullable=True)

    deliverable = relationship("AgencyDeliverable", back_populates="quality_reviews")


class AgencyHumanApproval(Base):
    """Table R006: agency_human_approvals — Module 6 Human Approval System Record"""
    __tablename__ = "agency_human_approvals"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    approval_type: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    entity_type: Mapped[str] = mapped_column(String(100), nullable=False)
    entity_id: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="PENDING", nullable=False, index=True)
    telegram_message_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    deleted_by: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid(as_uuid=True), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    created_by: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid(as_uuid=True), nullable=True)
    updated_by: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid(as_uuid=True), nullable=True)


class AgencyUploadPackage(Base):
    """Table R007: agency_upload_packages — Module 8 Upload Assistant Package Record"""
    __tablename__ = "agency_upload_packages"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    proposal_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("agency_proposals.id", ondelete="CASCADE"), nullable=False, index=True)
    
    platform_name: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    package_name: Mapped[str] = mapped_column(String(255), nullable=False)
    file_paths: Mapped[dict] = mapped_column(JSON, nullable=False)
    upload_instructions: Mapped[str] = mapped_column(Text, nullable=False)
    captions: Mapped[str] = mapped_column(Text, nullable=False)
    descriptions: Mapped[str] = mapped_column(Text, nullable=False)
    tags: Mapped[dict] = mapped_column(JSON, nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="READY_FOR_OWNER_UPLOAD", nullable=False, index=True)

    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    deleted_by: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid(as_uuid=True), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    created_by: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid(as_uuid=True), nullable=True)
    updated_by: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid(as_uuid=True), nullable=True)


class AgencyClientCommunication(Base):
    """Table R008: agency_client_communications — Module 9 Client Communication Record"""
    __tablename__ = "agency_client_communications"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    proposal_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("agency_proposals.id", ondelete="CASCADE"), nullable=False, index=True)
    
    message_type: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    client_name: Mapped[str] = mapped_column(String(255), nullable=False)
    message_body: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="PENDING_APPROVAL", nullable=False, index=True)
    telegram_message_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    deleted_by: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid(as_uuid=True), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    created_by: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid(as_uuid=True), nullable=True)
    updated_by: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid(as_uuid=True), nullable=True)


class AgencyPortfolioItem(Base):
    """Table R009: agency_portfolio_items — Module 10 Portfolio Intelligence Record"""
    __tablename__ = "agency_portfolio_items"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    proposal_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("agency_proposals.id", ondelete="CASCADE"), nullable=False, index=True)
    
    project_name: Mapped[str] = mapped_column(String(255), nullable=False)
    case_study_payload: Mapped[dict] = mapped_column(JSON, nullable=False)
    portfolio_entry_payload: Mapped[dict] = mapped_column(JSON, nullable=False)
    website_update_payload: Mapped[dict] = mapped_column(JSON, nullable=False)
    social_posts: Mapped[dict] = mapped_column(JSON, nullable=False)
    video_script: Mapped[str] = mapped_column(Text, nullable=False)
    achievement_report: Mapped[dict] = mapped_column(JSON, nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="PUBLISHED", nullable=False, index=True)

    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    deleted_by: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid(as_uuid=True), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    created_by: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid(as_uuid=True), nullable=True)
    updated_by: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid(as_uuid=True), nullable=True)


class AgencyLearningLog(Base):
    """Table R010: agency_learning_logs — Module 11 Learning Intelligence Record"""
    __tablename__ = "agency_learning_logs"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    proposal_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("agency_proposals.id", ondelete="CASCADE"), nullable=False, index=True)
    
    proposal_win_rate: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)
    client_rating: Mapped[float] = mapped_column(Float, default=5.0, nullable=False)
    delivery_quality_score: Mapped[float] = mapped_column(Float, default=88.5, nullable=False)
    time_taken_days: Mapped[int] = mapped_column(Integer, default=14, nullable=False)
    actual_profit: Mapped[float] = mapped_column(Float, default=700.0, nullable=False)
    
    mistakes_logged: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    prompt_optimizations: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    workflow_optimizations: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    deleted_by: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid(as_uuid=True), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    created_by: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid(as_uuid=True), nullable=True)
    updated_by: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid(as_uuid=True), nullable=True)


class AgencyGrowthSuggestion(Base):
    """Table R011: agency_growth_suggestions — Module 12 Business Growth Intelligence Record"""
    __tablename__ = "agency_growth_suggestions"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    suggestion_type: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    estimated_revenue_impact: Mapped[float] = mapped_column(Float, default=5000.0, nullable=False)
    implementation_difficulty: Mapped[str] = mapped_column(String(50), default="LOW", nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="ACTIVE", nullable=False, index=True)

    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    deleted_by: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid(as_uuid=True), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    created_by: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid(as_uuid=True), nullable=True)
    updated_by: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid(as_uuid=True), nullable=True)


class AgencyCapabilityEvaluation(Base):
    """Table R012: agency_capability_evaluations — Capability Decision Engine Record"""
    __tablename__ = "agency_capability_evaluations"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    opportunity_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("agency_opportunities.id", ondelete="CASCADE"), nullable=False, index=True)
    
    capability_score: Mapped[float] = mapped_column(Float, nullable=False, index=True)
    confidence_score: Mapped[float] = mapped_column(Float, default=90.0, nullable=False)
    automation_level: Mapped[str] = mapped_column(String(50), nullable=False, index=True)  # FULLY_AUTOMATED, AI_ASSISTED, HUMAN_EXPERT_REQUIRED, REJECT_OPPORTUNITY
    
    criteria_scores: Mapped[dict] = mapped_column(JSON, nullable=False)
    risk_summary: Mapped[dict] = mapped_column(JSON, nullable=False)
    required_human_actions: Mapped[dict] = mapped_column(JSON, nullable=False)
    recommended_workflow: Mapped[str] = mapped_column(String(100), nullable=False)
    estimated_cost: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    estimated_time_days: Mapped[int] = mapped_column(Integer, default=7, nullable=False)
    expected_profit: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    recommendation: Mapped[str] = mapped_column(Text, nullable=False)
    
    status: Mapped[str] = mapped_column(String(50), default="PENDING_APPROVAL", nullable=False, index=True)  # PENDING_APPROVAL, APPROVED, REJECTED, ASSIGNED_HUMAN
    telegram_message_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    deleted_by: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid(as_uuid=True), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    created_by: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid(as_uuid=True), nullable=True)
    updated_by: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid(as_uuid=True), nullable=True)

    opportunity = relationship("AgencyOpportunity", back_populates="capability_evaluations")
