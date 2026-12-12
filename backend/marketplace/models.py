"""
AI Money Machine OS (AMMOS) v2 - Wave 6 Marketplace Models & Schemas
Defines the 15-field NormalizedOpportunity model, ConnectorConfig, ConnectorStatus, and API payload schemas.
"""

from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
import uuid
from pydantic import BaseModel, Field, field_validator


class NormalizedOpportunity(BaseModel):
    """
    Unified Normalized Opportunity Record.
    Every marketplace connector returns exactly this normalized schema.
    No platform-specific fields are exposed outside the connector.
    """
    id: str = Field(default_factory=lambda: f"norm_{uuid.uuid4().hex[:12]}", description="Unique Normalized Opportunity UUID")
    source: str = Field(description="Ingestion channel type (API, SCRAPER, RSS, MANUAL, CSV)")
    provider: str = Field(description="Marketplace provider identifier (e.g. upwork, freelancer, fiverr, reddit)")
    title: str = Field(description="Normalized opportunity title")
    description: str = Field(default="", description="Detailed opportunity requirements text")
    budget: float = Field(default=0.0, description="Stated or estimated budget in USD")
    skills: List[str] = Field(default_factory=list, description="Extracted required technical skills")
    category: str = Field(default="GENERAL", description="Normalized domain category")
    deadline: Optional[str] = Field(default=None, description="Optional completion deadline ISO timestamp")
    risk_score: float = Field(default=0.2, description="Normalized risk score (0.0 to 1.0)")
    profit_score: float = Field(default=0.0, description="Calculated net profit estimate in USD")
    priority_score: float = Field(default=50.0, description="Composite priority queue score (0.0 to 100.0)")
    confidence_score: float = Field(default=0.7, description="Normalized lead quality confidence score (0.0 to 1.0)")
    discovery_time: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat(), description="ISO timestamp when discovered")
    raw_metadata: Dict[str, Any] = Field(default_factory=dict, description="Internal raw provider payload (encapsulated)")
    normalized_metadata: Dict[str, Any] = Field(default_factory=dict, description="AMMOS processing & scoring metadata")

    @field_validator("risk_score", "confidence_score")
    @classmethod
    def validate_normalized_scores(cls, v: float) -> float:
        return max(0.0, min(1.0, float(v)))

    @field_validator("priority_score")
    @classmethod
    def validate_priority_score(cls, v: float) -> float:
        return max(0.0, min(100.0, float(v)))


class ConnectorConfig(BaseModel):
    """Configuration settings for a Marketplace Connector."""
    connector_id: str = Field(description="Unique connector identifier")
    name: str = Field(description="Human-readable connector name")
    source_type: str = Field(default="API", description="Channel type (API, SCRAPER, RSS, FILE, MANUAL)")
    enabled: bool = Field(default=True, description="Whether connector is enabled for polling")
    poll_interval_seconds: int = Field(default=300, description="Polling interval in seconds")
    timeout_seconds: int = Field(default=30, description="Request timeout in seconds")
    max_retries: int = Field(default=3, description="Maximum retry count")
    auth_credentials: Dict[str, Any] = Field(default_factory=dict, description="Encrypted credentials or API keys")
    custom_settings: Dict[str, Any] = Field(default_factory=dict, description="Connector specific parameters")


class ConnectorStatus(BaseModel):
    """Operational status and diagnostics for a connector."""
    connector_id: str
    name: str
    enabled: bool
    health_status: str = Field(default="HEALTHY", description="HEALTHY, DEGRADED, UNHEALTHY")
    last_run_at: Optional[str] = None
    total_opportunities_discovered: int = 0
    successful_runs: int = 0
    failed_runs: int = 0
    avg_latency_ms: float = 0.0
    last_error: Optional[str] = None


class ManualImportRequestSchema(BaseModel):
    """API Schema for manually importing a single lead."""
    title: str = Field(description="Opportunity title")
    description: str = Field(description="Requirement description text")
    provider: Optional[str] = Field(default="manual_import")
    budget: Optional[float] = Field(default=0.0)
    skills: Optional[List[str]] = Field(default_factory=list)
    category: Optional[str] = Field(default="GENERAL")
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict)


class CSVImportRequestSchema(BaseModel):
    """API Schema for batch importing leads via CSV data."""
    provider: Optional[str] = Field(default="csv_import")
    csv_rows: List[Dict[str, Any]] = Field(description="List of CSV row dictionaries")


class MarketplaceFilterSchema(BaseModel):
    """API Schema for searching and filtering discovered opportunities."""
    q: Optional[str] = Field(default=None, description="Search query across title, description, skills")
    provider: Optional[str] = None
    source: Optional[str] = None
    category: Optional[str] = None
    min_budget: Optional[float] = None
    max_budget: Optional[float] = None
    min_priority: Optional[float] = None
    max_risk: Optional[float] = None


class PaginatedMarketplaceResponse(BaseModel):
    """Paginated API response for Marketplace Opportunity lists."""
    items: List[NormalizedOpportunity]
    total: int
    page: int
    limit: int
    pages: int
