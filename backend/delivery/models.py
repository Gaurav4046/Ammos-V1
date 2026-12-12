"""
AI Money Machine OS (AMMOS) v2 - Autonomous Delivery Intelligence Models & Schemas
Defines 16 Project Types, Work Packages (Epics/Features/Tasks), QA Scorecards, Artifacts,
Client Handover Packages, Change Requests, Bugs, Deployment Options (Free vs Paid), Maintenance, and Learning Logs.
"""

from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
import enum
import uuid
from pydantic import BaseModel, Field


class ProjectType(str, enum.Enum):
    """16 Autonomous Delivery Project Types Taxonomy."""
    WEBSITE = "WEBSITE"
    WEB_APP = "WEB_APP"
    LANDING_PAGE = "LANDING_PAGE"
    PYTHON_AUTOMATION = "PYTHON_AUTOMATION"
    AI_AGENT = "AI_AGENT"
    CHATBOT = "CHATBOT"
    API = "API"
    SEO = "SEO"
    CONTENT_WRITING = "CONTENT_WRITING"
    BLOG_DOCS = "BLOG_DOCS"
    LOGO_BRANDING = "LOGO_BRANDING"
    CANVA_MARKETING = "CANVA_MARKETING"
    DATA_ANALYSIS = "DATA_ANALYSIS"
    DASHBOARD = "DASHBOARD"
    SCRAPER_ETL = "SCRAPER_ETL"
    DESKTOP_MOBILE_APP = "DESKTOP_MOBILE_APP"


class DeliveryStatus(str, enum.Enum):
    """Delivery Project Lifecycle Stages."""
    PLANNED = "PLANNED"
    IN_PROGRESS = "IN_PROGRESS"
    QA_AUDIT = "QA_AUDIT"
    CLIENT_HANDOVER = "CLIENT_HANDOVER"
    COMPLETED = "COMPLETED"
    PAUSED = "PAUSED"
    BLOCKED = "BLOCKED"


class CEODeliveryDecision(str, enum.Enum):
    """Master Brain Delivery Strategic Decisions."""
    CONTINUE = "CONTINUE"
    PAUSE = "PAUSE"
    REPLAN = "REPLAN"
    REQUEST_CLIENT_INPUT = "REQUEST_CLIENT_INPUT"
    UPSELL = "UPSELL"
    ESCALATE = "ESCALATE"
    ROLLBACK = "ROLLBACK"
    RELEASE = "RELEASE"
    CLOSE_PROJECT = "CLOSE_PROJECT"


class DeliveryProjectRecord(BaseModel):
    """Core Delivery Project Tracking Record."""
    id: str = Field(default_factory=lambda: f"prj_{uuid.uuid4().hex[:12]}")
    opportunity_id: Optional[str] = None
    client_id: Optional[str] = None
    project_name: str
    project_type: ProjectType = Field(default=ProjectType.WEB_APP)
    status: DeliveryStatus = Field(default=DeliveryStatus.PLANNED)
    progress_percent: float = Field(default=0.0, description="0.0 to 100.0%")
    start_date: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    target_completion_date: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    actual_completion_date: Optional[str] = None
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class WorkPackageRecord(BaseModel):
    """Structured Epic/Feature/Task Breakdown Item."""
    id: str = Field(default_factory=lambda: f"wp_{uuid.uuid4().hex[:12]}")
    project_id: str
    epic_name: str
    feature_name: str
    task_title: str
    acceptance_criteria: str = Field(default="Feature meets specifications and passes automated unit tests.")
    estimated_hours: float = Field(default=4.0)
    actual_hours: float = Field(default=0.0)
    priority: str = Field(default="MEDIUM", description="LOW, MEDIUM, HIGH, URGENT")
    risk_level: str = Field(default="LOW", description="LOW, MEDIUM, HIGH")
    status: str = Field(default="TODO", description="TODO, IN_PROGRESS, DONE")
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class QAAuditRecord(BaseModel):
    """Automated Quality Assurance Verification Audit."""
    id: str = Field(default_factory=lambda: f"qa_{uuid.uuid4().hex[:12]}")
    project_id: str
    code_quality_score: float = Field(default=95.0, description="0 to 100")
    architecture_score: float = Field(default=92.0)
    performance_score: float = Field(default=90.0)
    security_score: float = Field(default=96.0)
    doc_score: float = Field(default=94.0)
    composite_qa_score: float = Field(default=93.4)
    issues_detected: List[Dict[str, Any]] = Field(default_factory=list)
    status: str = Field(default="PASSED", description="PASSED, FAILED, WARNINGS")
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class ArtifactBundleRecord(BaseModel):
    """Auto-Generated Project Documentation & Deliverable Bundle."""
    id: str = Field(default_factory=lambda: f"art_{uuid.uuid4().hex[:12]}")
    project_id: str
    readme_md: str
    installation_guide: str
    deployment_guide: str
    user_manual: str
    developer_guide: str
    api_docs: str
    license_text: str = Field(default="MIT License")
    delivery_checklist: List[str] = Field(default_factory=list)
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class HandoverPackageRecord(BaseModel):
    """Complete Client Delivery & Handover Package."""
    id: str = Field(default_factory=lambda: f"hnd_{uuid.uuid4().hex[:12]}")
    project_id: str
    client_id: Optional[str] = None
    human_filename: str = Field(default="Delivery Package - Client Handover.zip", description="Human readable document filename")
    deliverables: List[str] = Field(default_factory=list)
    deployment_instructions: str
    credentials_checklist: List[str] = Field(default_factory=list)
    warranty_terms: str = Field(default="14-Day Post-Handover Bug Fix & SLA Guarantee Included.")
    upsell_suggestions: List[str] = Field(default_factory=list)
    status: str = Field(default="PREPARED", description="PREPARED, HANDED_OVER, ACCEPTED")
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class ChangeRequestRecord(BaseModel):
    """Scope/Timeline/Cost Change Request Item."""
    id: str = Field(default_factory=lambda: f"cr_{uuid.uuid4().hex[:12]}")
    project_id: str
    title: str
    requested_by: str = Field(default="CLIENT")
    scope_impact: str
    timeline_impact_days: int = Field(default=0)
    cost_impact_usd: float = Field(default=0.0)
    status: str = Field(default="PENDING", description="PENDING, APPROVED, REJECTED")
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class DeliveryBugRecord(BaseModel):
    """Bug & Defect Tracking Item."""
    id: str = Field(default_factory=lambda: f"bug_{uuid.uuid4().hex[:12]}")
    project_id: str
    title: str
    severity: str = Field(default="MEDIUM", description="LOW, MEDIUM, HIGH, CRITICAL")
    root_cause: str = Field(default="Unchecked edge case handling.")
    fix_description: str = Field(default="")
    is_regression: bool = Field(default=False)
    status: str = Field(default="OPEN", description="OPEN, IN_FIX, RESOLVED, CLOSED")
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class DeploymentTargetSpec(BaseModel):
    """Deployment Target Specification (Free vs Recommended Paid Options)."""
    id: str = Field(default_factory=lambda: f"dep_{uuid.uuid4().hex[:12]}")
    project_id: str
    target_platform: str = Field(default="VERCEL", description="VERCEL, DOCKER, VPS, RAILWAY, HOSTINGER, AWS")
    free_option: Dict[str, Any] = Field(description="100% Free deployment tier instructions & limits")
    recommended_paid_option: Dict[str, Any] = Field(description="Recommended production paid tier ($/month)")
    status: str = Field(default="GENERATED")
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class MaintenancePlanRecord(BaseModel):
    """Recurring Maintenance & Security Update Plan."""
    id: str = Field(default_factory=lambda: f"mnt_{uuid.uuid4().hex[:12]}")
    project_id: str
    maintenance_type: str = Field(default="SECURITY_AND_DEPENDENCIES")
    schedule: str = Field(default="MONTHLY")
    tasks: List[str] = Field(default_factory=list)
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class PostDeliveryLearningRecord(BaseModel):
    """Post-Delivery Retrospective & Reusable Component Asset Log."""
    id: str = Field(default_factory=lambda: f"lrn_{uuid.uuid4().hex[:12]}")
    project_id: str
    estimated_hours: float
    actual_hours: float
    profit_usd: float
    client_satisfaction: float = Field(default=5.0, description="1.0 to 5.0")
    lessons_learned: List[str] = Field(default_factory=list)
    reusable_components: List[str] = Field(default_factory=list)
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class CEODeliveryDashboardData(BaseModel):
    """Unified CEO Autonomous Delivery Center Dashboard Data."""
    running_projects: List[Dict[str, Any]] = Field(default_factory=list)
    blocked_projects: List[Dict[str, Any]] = Field(default_factory=list)
    qa_status_summary: Dict[str, Any] = Field(default_factory=dict)
    upcoming_deliveries: List[Dict[str, Any]] = Field(default_factory=list)
    overdue_tasks: List[Dict[str, Any]] = Field(default_factory=list)
    maintenance_queue: List[Dict[str, Any]] = Field(default_factory=list)
    change_requests: List[Dict[str, Any]] = Field(default_factory=list)
    bug_trends: Dict[str, Any] = Field(default_factory=dict)
    delivery_health_score: float = Field(default=96.5)
    recommended_master_brain_actions: List[Dict[str, Any]] = Field(default_factory=list)
