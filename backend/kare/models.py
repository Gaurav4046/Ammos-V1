"""
AI Money Machine OS (AMMOS) v2 - Knowledge & Asset Reuse Engine (KARE) Models
Defines core schemas for Reusable Assets, Project Asset Bundles, Similarity Search Results,
Auto-Reuse Recommendations, Asset Quality Updates, and CEO Reuse Dashboard Insights.
"""

from enum import Enum
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
from pydantic import BaseModel, Field


class AssetCategoryEnum(str, Enum):
    """30+ Supported Reusable Asset Categories."""
    PROPOSAL_TEMPLATE = "PROPOSAL_TEMPLATE"
    REQUIREMENTS_SPEC = "REQUIREMENTS_SPEC"
    ARCHITECTURE_BLUEPRINT = "ARCHITECTURE_BLUEPRINT"
    PROMPT_TEMPLATE = "PROMPT_TEMPLATE"
    AI_CONVERSATION_LOG = "AI_CONVERSATION_LOG"
    CODE_SNIPPET = "CODE_SNIPPET"
    UI_COMPONENT = "UI_COMPONENT"
    DESIGN_TEMPLATE = "DESIGN_TEMPLATE"
    BRAND_IDENTITY_PACK = "BRAND_IDENTITY_PACK"
    LOGO_VECTOR = "LOGO_VECTOR"
    COLOR_PALETTE = "COLOR_PALETTE"
    ICON_SET = "ICON_SET"
    REUSABLE_IMAGE = "REUSABLE_IMAGE"
    VIDEO_ASSET = "VIDEO_ASSET"
    CONTRACT_SOW = "CONTRACT_SOW"
    CONTRACT_NDA = "CONTRACT_NDA"
    INVOICE_TEMPLATE = "INVOICE_TEMPLATE"
    QA_TEST_CHECKLIST = "QA_TEST_CHECKLIST"
    DELIVERY_PACKAGE = "DELIVERY_PACKAGE"
    DEPLOYMENT_GUIDE = "DEPLOYMENT_GUIDE"
    CLIENT_FEEDBACK_LOG = "CLIENT_FEEDBACK_LOG"
    OBJECTION_HANDLING_PLAYBOOK = "OBJECTION_HANDLING_PLAYBOOK"
    NEGOTIATION_STRATEGY = "NEGOTIATION_STRATEGY"
    PRICING_DECISION_RULE = "PRICING_DECISION_RULE"
    TIMELINE_WBS = "TIMELINE_WBS"
    LESSONS_LEARNED = "LESSONS_LEARNED"


class ReusableAsset(BaseModel):
    """Individual Reusable Asset record stored in KARE Permanent Asset Library."""
    asset_id: str = Field(description="Unique asset identifier (e.g. ast_prop_fastapi_01)")
    asset_name: str
    category: AssetCategoryEnum
    domain: str = Field(default="GENERAL")
    content_payload: Any = Field(description="Content text, code snippet, template JSON, or asset URL")
    tags: List[str] = Field(default_factory=list)
    quality_score: float = Field(default=90.0, description="0 - 100 quality rating score")
    reuse_count: int = Field(default=1, description="Count of times this asset has been reused across projects")
    revenue_enabled_usd: float = Field(default=0.0, description="Cumulative project revenue facilitated")
    profit_enabled_usd: float = Field(default=0.0, description="Cumulative net profit facilitated")
    time_saved_hours_total: float = Field(default=0.0, description="Total hours saved across all reuses")
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    last_reused_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class ProjectAssetBundle(BaseModel):
    """Complete 30+ Asset Bundle captured from a completed project."""
    project_id: str
    project_title: str
    domain: str
    stated_budget_usd: float
    actual_profit_usd: float
    time_taken_hours: float
    required_capabilities: List[str]
    assets: Dict[str, Any] = Field(description="Map of category -> asset payload")
    client_csat_score: float = Field(default=98.0)
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class SimilarityMatchItem(BaseModel):
    """Matching historical asset or project result."""
    source_id: str
    source_type: str = Field(description="PROJECT_BUNDLE or ASSET")
    title: str
    domain: str
    similarity_score: float = Field(description="0 - 100% similarity score")
    matched_tags: List[str]
    reusable_asset_categories: List[str]


class SimilaritySearchResult(BaseModel):
    """Overall Similarity Engine search result for a new incoming project."""
    query_title: str
    detected_domain: str
    overall_similarity_score: float = Field(description="0 - 100% highest overall match")
    overall_reuse_score: float = Field(description="0 - 100% reusable content potential")
    estimated_time_saved_hours: float
    estimated_cost_saved_usd: float
    estimated_profit_increase_usd: float
    top_matches: List[SimilarityMatchItem]


class AutoReuseRecommendation(BaseModel):
    """Turnkey Auto-Reuse Recommendation Package for a project."""
    project_title: str
    recommended_proposal_template_id: Optional[str] = None
    recommended_architecture_id: Optional[str] = None
    recommended_timeline_wbs_id: Optional[str] = None
    recommended_qa_checklist_id: Optional[str] = None
    recommended_prompt_ids: List[str] = Field(default_factory=list)
    recommended_code_component_ids: List[str] = Field(default_factory=list)
    recommended_design_asset_ids: List[str] = Field(default_factory=list)
    estimated_turnaround_reduction_pct: float = Field(default=65.0)
    recommendation_summary: str


class CEOReuseDashboardData(BaseModel):
    """Unified CEO Knowledge & Asset Reuse Dashboard Insights."""
    total_reusable_assets: int
    total_project_bundles: int
    overall_hours_saved_total: float
    overall_cost_saved_usd_total: float
    most_reused_assets: List[Dict[str, Any]]
    most_valuable_templates: List[Dict[str, Any]]
    top_revenue_templates: List[Dict[str, Any]]
    highest_roi_assets: List[Dict[str, Any]]
    frequently_used_prompts: List[Dict[str, Any]]
    top_performing_workflows: List[Dict[str, Any]]
    most_successful_proposals: List[Dict[str, Any]]
    most_successful_negotiations: List[Dict[str, Any]]
