"""
AI Money Machine OS (AMMOS) v2 - Capability Decomposer & Availability Matrix
Decomposes incoming project requirements into atomic capabilities across any domain.
Evaluates AI automation %, human vs AI effort, tool requirements, and buildability.
"""

from enum import Enum
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
import structlog

logger = structlog.get_logger("ammos.capability.decomposer")


class CapabilityAvailability(str, Enum):
    """Availability classification for a required capability."""
    ALREADY_EXISTS = "ALREADY_EXISTS"
    AI_PERFORMABLE = "AI_PERFORMABLE"
    NEEDS_HUMAN = "NEEDS_HUMAN"
    EXTERNAL_TOOL = "EXTERNAL_TOOL"
    NEW_WORKFLOW_REQUIRED = "NEW_WORKFLOW_REQUIRED"
    MARKETPLACE_PURCHASE = "MARKETPLACE_PURCHASE"
    PARTNER = "PARTNER"


class CapabilityRequirement(BaseModel):
    """Atomic capability breakdown item for a project."""
    name: str = Field(description="Capability name (e.g. GRAPHIC_DESIGN, PYTHON_CODING)")
    domain: str = Field(description="Industry domain (e.g. DESIGN, PROGRAMMING, MARKETING, LEGAL, FINANCE, 3D)")
    availability: CapabilityAvailability = Field(description="Current availability state")
    ai_automation_pct: float = Field(default=80.0, description="Percentage of task automated by AI (0 - 100%)")
    estimated_human_hours: float = Field(default=0.2, description="Required human oversight/expert hours")
    estimated_ai_hours: float = Field(default=0.5, description="Required AI generation/execution hours")
    ai_token_cost_usd: float = Field(default=0.30, description="Estimated AI API / LLM / compute cost in USD")
    tool_or_partner_cost_usd: float = Field(default=0.0, description="External tool or partner cost in USD")
    can_be_built_quickly: bool = Field(default=True, description="Whether missing capability can be built in <= 2 hrs")


class CapabilityDecompositionResult(BaseModel):
    """Full decomposition result for an incoming project."""
    project_title: str
    detected_domain: str
    capabilities: List[CapabilityRequirement]
    total_human_hours: float
    total_ai_hours: float
    overall_automation_pct: float
    estimated_delivery_time_hours: float
    total_internal_cost_usd: float
    capabilities_available_count: int
    capabilities_missing_count: int
    buildable_capabilities_count: int


# Domain & Capability Knowledge Base Registry
KNOWN_CAPABILITIES_MAP = {
    # DESIGN & GRAPHICS
    "logo": ("DESIGN", "GRAPHIC_DESIGN", CapabilityAvailability.AI_PERFORMABLE, 90.0, 0.1, 0.3, 0.20),
    "graphic": ("DESIGN", "GRAPHIC_DESIGN", CapabilityAvailability.AI_PERFORMABLE, 85.0, 0.15, 0.4, 0.25),
    "canva": ("DESIGN", "TEMPLATE_DESIGN", CapabilityAvailability.ALREADY_EXISTS, 85.0, 0.15, 0.4, 0.20),
    "banner": ("DESIGN", "MARKETING_GRAPHICS", CapabilityAvailability.AI_PERFORMABLE, 90.0, 0.1, 0.3, 0.15),
    "ui": ("DESIGN", "UI_UX_DESIGN", CapabilityAvailability.AI_PERFORMABLE, 80.0, 0.3, 0.8, 0.50),
    "ux": ("DESIGN", "UI_UX_DESIGN", CapabilityAvailability.AI_PERFORMABLE, 80.0, 0.3, 0.8, 0.50),
    "branding": ("DESIGN", "BRAND_IDENTITY", CapabilityAvailability.AI_PERFORMABLE, 85.0, 0.2, 0.6, 0.40),
    "presentation": ("DESIGN", "SLIDE_DECK_DESIGN", CapabilityAvailability.AI_PERFORMABLE, 85.0, 0.2, 0.5, 0.30),

    # PROGRAMMING & AUTOMATION
    "python": ("PROGRAMMING", "PYTHON_CODING", CapabilityAvailability.ALREADY_EXISTS, 85.0, 0.2, 0.6, 0.30),
    "fastapi": ("PROGRAMMING", "BACKEND_API", CapabilityAvailability.ALREADY_EXISTS, 90.0, 0.3, 0.8, 0.40),
    "api": ("PROGRAMMING", "API_INTEGRATION", CapabilityAvailability.ALREADY_EXISTS, 85.0, 0.2, 0.5, 0.30),
    "bot": ("AUTOMATION", "AI_BOT_DEVELOPMENT", CapabilityAvailability.ALREADY_EXISTS, 85.0, 0.2, 0.7, 0.40),
    "scraping": ("AUTOMATION", "WEB_SCRAPING", CapabilityAvailability.ALREADY_EXISTS, 90.0, 0.15, 0.5, 0.20),
    "scraper": ("AUTOMATION", "WEB_SCRAPING", CapabilityAvailability.ALREADY_EXISTS, 90.0, 0.15, 0.5, 0.20),
    "automation": ("AUTOMATION", "WORKFLOW_AUTOMATION", CapabilityAvailability.ALREADY_EXISTS, 85.0, 0.2, 0.6, 0.30),
    "web": ("PROGRAMMING", "WEB_DEVELOPMENT", CapabilityAvailability.ALREADY_EXISTS, 80.0, 0.5, 1.2, 0.80),
    "react": ("PROGRAMMING", "FRONTEND_DEV", CapabilityAvailability.ALREADY_EXISTS, 85.0, 0.4, 1.0, 0.60),
    "nextjs": ("PROGRAMMING", "FRONTEND_DEV", CapabilityAvailability.ALREADY_EXISTS, 85.0, 0.4, 1.0, 0.60),

    # DATA & ANALYTICS
    "excel": ("ANALYTICS", "EXCEL_AUTOMATION", CapabilityAvailability.ALREADY_EXISTS, 90.0, 0.15, 0.4, 0.20),
    "powerbi": ("ANALYTICS", "BI_DASHBOARD", CapabilityAvailability.ALREADY_EXISTS, 85.0, 0.4, 1.0, 0.60),
    "power bi": ("ANALYTICS", "BI_DASHBOARD", CapabilityAvailability.ALREADY_EXISTS, 85.0, 0.4, 1.0, 0.60),
    "dashboard": ("ANALYTICS", "DASHBOARD_BUILDING", CapabilityAvailability.ALREADY_EXISTS, 85.0, 0.5, 1.2, 0.70),
    "sql": ("ANALYTICS", "DATABASE_ANALYTICS", CapabilityAvailability.ALREADY_EXISTS, 90.0, 0.15, 0.4, 0.20),

    # CONTENT & MARKETING
    "copywriting": ("MARKETING", "SEO_COPYWRITING", CapabilityAvailability.AI_PERFORMABLE, 95.0, 0.1, 0.3, 0.20),
    "article": ("CONTENT", "ARTICLE_GENERATION", CapabilityAvailability.AI_PERFORMABLE, 95.0, 0.1, 0.3, 0.20),
    "marketing": ("MARKETING", "DIGITAL_MARKETING", CapabilityAvailability.AI_PERFORMABLE, 85.0, 0.2, 0.5, 0.30),
    "seo": ("MARKETING", "SEO_OPTIMIZATION", CapabilityAvailability.AI_PERFORMABLE, 85.0, 0.15, 0.4, 0.20),

    # SPECIALIZED DOMAINS
    "3d": ("3D_GRAPHICS", "3D_MODELING", CapabilityAvailability.NEW_WORKFLOW_REQUIRED, 50.0, 2.0, 1.5, 1.50),
    "cad": ("ARCHITECTURE", "CAD_DRAFTING", CapabilityAvailability.PARTNER, 30.0, 4.0, 1.5, 3.00),
    "legal": ("LEGAL", "CONTRACT_REVIEW", CapabilityAvailability.AI_PERFORMABLE, 80.0, 0.5, 0.8, 0.80),
    "video": ("MEDIA", "VIDEO_EDITING", CapabilityAvailability.EXTERNAL_TOOL, 65.0, 1.0, 1.0, 1.20),
}


class CapabilityDecomposer:
    """Decomposes projects into capability matrices regardless of service classification."""

    def decompose(
        self,
        title: str,
        description: str = "",
        required_skills: Optional[List[str]] = None,
        category: str = "GENERAL",
        human_hourly_rate: float = 35.0
    ) -> CapabilityDecompositionResult:
        """Decompose a project into required capabilities and effort breakdown."""
        skills = [s.lower().strip() for s in (required_skills or [])]
        combined_text = f"{title} {description} {' '.join(skills)}".lower()

        matched_capabilities: List[CapabilityRequirement] = []
        detected_domains = set()

        # 1. Match text against Capability Map
        for keyword, data in KNOWN_CAPABILITIES_MAP.items():
            if keyword in combined_text:
                domain, cap_name, avail, auto_pct, h_hrs, ai_hrs, token_cost = data
                detected_domains.add(domain)

                # Avoid duplicate capability names
                if not any(c.name == cap_name for c in matched_capabilities):
                    matched_capabilities.append(
                        CapabilityRequirement(
                            name=cap_name,
                            domain=domain,
                            availability=avail,
                            ai_automation_pct=auto_pct,
                            estimated_human_hours=h_hrs,
                            estimated_ai_hours=ai_hrs,
                            ai_token_cost_usd=token_cost,
                            tool_or_partner_cost_usd=0.0,
                            can_be_built_quickly=(h_hrs <= 2.0)
                        )
                    )

        # 2. Fallback if no specific keywords matched
        if not matched_capabilities:
            matched_capabilities.append(
                CapabilityRequirement(
                    name="GENERAL_EXECUTION",
                    domain=category.upper() if category else "GENERAL",
                    availability=CapabilityAvailability.AI_PERFORMABLE,
                    ai_automation_pct=85.0,
                    estimated_human_hours=0.3,
                    estimated_ai_hours=0.7,
                    ai_token_cost_usd=0.30,
                    tool_or_partner_cost_usd=0.0,
                    can_be_built_quickly=True
                )
            )
            detected_domains.add(category.upper())

        # 3. Always include Delivery & Client Communication capability
        matched_capabilities.append(
            CapabilityRequirement(
                name="CLIENT_DELIVERY_PACKAGING",
                domain="OPERATIONS",
                availability=CapabilityAvailability.ALREADY_EXISTS,
                ai_automation_pct=95.0,
                estimated_human_hours=0.05,
                estimated_ai_hours=0.15,
                ai_token_cost_usd=0.05,
                tool_or_partner_cost_usd=0.0,
                can_be_built_quickly=True
            )
        )

        # 4. Aggregations
        total_human_hours = sum(c.estimated_human_hours for c in matched_capabilities)
        total_ai_hours = sum(c.estimated_ai_hours for c in matched_capabilities)

        # Average automation % across capabilities
        overall_automation_pct = round(
            sum(c.ai_automation_pct for c in matched_capabilities) / len(matched_capabilities),
            1
        )

        # Internal cost = (human_hours * human_rate) + ai_token_costs + tool/partner costs
        total_internal_cost = sum(
            (c.estimated_human_hours * human_hourly_rate) + c.ai_token_cost_usd + c.tool_or_partner_cost_usd
            for c in matched_capabilities
        )

        avail_count = sum(1 for c in matched_capabilities if c.availability in [CapabilityAvailability.ALREADY_EXISTS, CapabilityAvailability.AI_PERFORMABLE])
        missing_count = sum(1 for c in matched_capabilities if c.availability not in [CapabilityAvailability.ALREADY_EXISTS, CapabilityAvailability.AI_PERFORMABLE])
        buildable_count = sum(1 for c in matched_capabilities if c.can_be_built_quickly)

        primary_domain = list(detected_domains)[0] if detected_domains else "GENERAL"

        result = CapabilityDecompositionResult(
            project_title=title,
            detected_domain=primary_domain,
            capabilities=matched_capabilities,
            total_human_hours=round(total_human_hours, 2),
            total_ai_hours=round(total_ai_hours, 2),
            overall_automation_pct=overall_automation_pct,
            estimated_delivery_time_hours=round(total_human_hours + total_ai_hours, 2),
            total_internal_cost_usd=round(total_internal_cost, 2),
            capabilities_available_count=avail_count,
            capabilities_missing_count=missing_count,
            buildable_capabilities_count=buildable_count
        )

        logger.debug("Decomposed project into capabilities", title=title, domain=primary_domain, caps_count=len(matched_capabilities), internal_cost=result.total_internal_cost_usd)
        return result


# Singleton Instance
capability_decomposer = CapabilityDecomposer()
