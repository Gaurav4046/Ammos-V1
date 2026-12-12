"""
AI Money Machine OS (AMMOS) v2 - Wave 5 Execution Models & Schemas
Defines Execution workflow states, 5 Execution Types, Task DAG & Artifact models, and API payload schemas.
"""

from enum import Enum
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
import uuid
from pydantic import BaseModel, Field


class ExecutionType(str, Enum):
    """Supported Execution Types in Wave 5."""
    WEBSITE_PROJECT = "WEBSITE_PROJECT"
    PYTHON_AUTOMATION = "PYTHON_AUTOMATION"
    CONTENT_WRITING = "CONTENT_WRITING"
    SEO_WORK = "SEO_WORK"
    CANVA_DESIGN = "CANVA_DESIGN"


class ExecutionStatus(str, Enum):
    """Lifecycle states for Autonomous Task Execution State Machine."""
    PLANNED = "PLANNED"
    READY = "READY"
    RUNNING = "RUNNING"
    WAITING_USER_ACTION = "WAITING_USER_ACTION"
    RESUMED = "RESUMED"
    QA_PENDING = "QA_PENDING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"


class ArtifactType(str, Enum):
    """Types of generated output artifacts."""
    FILE = "FILE"
    FOLDER = "FOLDER"
    REPORT = "REPORT"
    ASSET = "ASSET"
    LOG = "LOG"


class ArtifactItem(BaseModel):
    """Metadata tracking for a produced output artifact."""
    id: str = Field(default_factory=lambda: f"art_{uuid.uuid4().hex[:12]}", description="Unique Artifact UUID")
    execution_id: str = Field(description="Parent Execution Record ID")
    task_id: Optional[str] = Field(default=None, description="Task ID producing artifact")
    name: str = Field(description="Artifact display name")
    type: ArtifactType = Field(description="Type of artifact")
    file_path: str = Field(description="Relative or absolute storage path")
    size_bytes: int = Field(default=0, description="Size in bytes")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Artifact metadata")
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class ExecutionTask(BaseModel):
    """Single Work Breakdown Task within an Execution Plan."""
    task_id: str = Field(default_factory=lambda: f"task_{uuid.uuid4().hex[:8]}")
    name: str = Field(description="Task title")
    description: str = Field(description="Detailed task instructions")
    assigned_skill: str = Field(description="Required skill capability")
    assigned_agent_id: Optional[str] = Field(default=None, description="Assigned agent ID")
    status: str = Field(default="PENDING", description="Task status (PENDING, RUNNING, COMPLETED, FAILED)")
    progress_percent: float = Field(default=0.0, description="Task progress (0.0 to 100.0)")
    retry_count: int = Field(default=0, description="Number of execution retries")
    artifacts: List[ArtifactItem] = Field(default_factory=list, description="Produced artifacts")
    output_log: Optional[str] = Field(default=None, description="Task execution logs")


class ExecutionPlan(BaseModel):
    """Full execution plan containing ordered task graph."""
    id: str = Field(default_factory=lambda: f"plan_{uuid.uuid4().hex[:12]}")
    execution_type: ExecutionType = Field(description="Execution domain type")
    proposal_id: Optional[str] = Field(default=None)
    requirement_id: Optional[str] = Field(default=None)
    title: str = Field(description="Plan title")
    tasks: List[ExecutionTask] = Field(default_factory=list, description="Ordered execution tasks")
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class ExecutionRecord(BaseModel):
    """Primary record backing Autonomous Execution Engine."""
    id: str = Field(default_factory=lambda: f"exec_{uuid.uuid4().hex[:12]}", description="Unique Execution UUID")
    proposal_id: Optional[str] = Field(default=None, description="Associated Proposal ID")
    requirement_id: Optional[str] = Field(default=None, description="Associated Requirement ID")
    opportunity_id: Optional[str] = Field(default=None, description="Associated Opportunity ID")
    title: str = Field(description="Execution title")
    execution_type: ExecutionType = Field(default=ExecutionType.WEBSITE_PROJECT)
    status: ExecutionStatus = Field(default=ExecutionStatus.PLANNED)
    plan: ExecutionPlan = Field(description="Task breakdown plan")
    progress_percent: float = Field(default=0.0, description="Overall execution progress (0.0 to 100.0)")
    overall_metrics: Dict[str, Any] = Field(default_factory=dict, description="Execution metrics")
    artifacts: List[ArtifactItem] = Field(default_factory=list, description="Aggregated artifacts")
    error_log: Optional[str] = Field(default=None, description="Error logs if failed")
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    updated_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    started_at: Optional[str] = Field(default=None)
    completed_at: Optional[str] = Field(default=None)


class CreateExecutionRequestSchema(BaseModel):
    """API Request Schema to create a new execution."""
    proposal_id: Optional[str] = Field(default=None, description="Proposal ID")
    requirement_id: Optional[str] = Field(default=None, description="Requirement Analysis ID")
    opportunity_id: Optional[str] = Field(default=None, description="Opportunity ID")
    title: Optional[str] = Field(default=None, description="Custom execution title override")
    execution_type: Optional[ExecutionType] = Field(default=ExecutionType.WEBSITE_PROJECT)
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict)


class ExecutionFilterSchema(BaseModel):
    """API Schema for searching and filtering execution records."""
    q: Optional[str] = Field(default=None, description="Search query term across title, task names")
    status: Optional[ExecutionStatus] = None
    execution_type: Optional[ExecutionType] = None
    proposal_id: Optional[str] = None
    opportunity_id: Optional[str] = None


class PaginatedExecutionResponse(BaseModel):
    """Paginated API response for Execution lists."""
    items: List[ExecutionRecord]
    total: int
    page: int
    limit: int
    pages: int
