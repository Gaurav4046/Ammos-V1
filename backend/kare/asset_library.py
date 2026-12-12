"""
AI Money Machine OS (AMMOS) v2 - KARE Asset Library
Maintains permanent store of 30+ reusable asset types across Code, Templates, Prompts, Contracts, QA, and Design.
"""

from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
import structlog

from backend.kare.models import ReusableAsset, AssetCategoryEnum, ProjectAssetBundle

logger = structlog.get_logger("ammos.kare.asset_library")


INITIAL_REUSABLE_ASSETS = [
    # PROPOSAL TEMPLATES
    ReusableAsset(
        asset_id="ast_prop_saas_01", asset_name="Enterprise SaaS Proposal Template",
        category=AssetCategoryEnum.PROPOSAL_TEMPLATE, domain="PROGRAMMING",
        content_payload="Executive summary, architecture diagram, 14-day delivery schedule, SLA & pricing.",
        tags=["proposal", "saas", "fastapi", "nextjs"], quality_score=96.0, reuse_count=14,
        revenue_enabled_usd=145000.0, profit_enabled_usd=130500.0, time_saved_hours_total=42.0
    ),
    ReusableAsset(
        asset_id="ast_prop_logo_01", asset_name="Turnkey Logo & Brand Package Proposal",
        category=AssetCategoryEnum.PROPOSAL_TEMPLATE, domain="DESIGN",
        content_payload="Vector branding proposal, 3 concept iterations, brand style guide deliverables.",
        tags=["proposal", "logo", "branding", "canva"], quality_score=98.0, reuse_count=22,
        revenue_enabled_usd=18500.0, profit_enabled_usd=17100.0, time_saved_hours_total=33.0
    ),

    # ARCHITECTURE BLUEPRINTS
    ReusableAsset(
        asset_id="ast_arch_fastapi_react_01", asset_name="FastAPI & React Microservice Blueprint",
        category=AssetCategoryEnum.ARCHITECTURE_BLUEPRINT, domain="PROGRAMMING",
        content_payload={"frontend": "Next.js App Router", "backend": "FastAPI + SQLAlchemy", "auth": "JWT SSO"},
        tags=["architecture", "fastapi", "react", "nextjs"], quality_score=95.0, reuse_count=18,
        revenue_enabled_usd=120000.0, profit_enabled_usd=108000.0, time_saved_hours_total=54.0
    ),

    # PROMPT TEMPLATES
    ReusableAsset(
        asset_id="ast_prm_code_gen_01", asset_name="Autonomous Python FastAPI Boilerplate Generator Prompt",
        category=AssetCategoryEnum.PROMPT_TEMPLATE, domain="PROGRAMMING",
        content_payload="System prompt enforcing clean architecture, Pydantic v2 schemas, and pytest fixtures.",
        tags=["prompt", "python", "fastapi", "generator"], quality_score=97.0, reuse_count=35,
        revenue_enabled_usd=160000.0, profit_enabled_usd=144000.0, time_saved_hours_total=70.0
    ),
    ReusableAsset(
        asset_id="ast_prm_logo_gen_01", asset_name="Midjourney/DALL-E Minimalist Tech Logo Prompt",
        category=AssetCategoryEnum.PROMPT_TEMPLATE, domain="DESIGN",
        content_payload="Vector minimalist emblem prompt with gold/navy hex tokens and SVG conversion guide.",
        tags=["prompt", "logo", "design", "midjourney"], quality_score=99.0, reuse_count=42,
        revenue_enabled_usd=24000.0, profit_enabled_usd=22200.0, time_saved_hours_total=63.0
    ),

    # CODE COMPONENTS
    ReusableAsset(
        asset_id="ast_code_auth_01", asset_name="FastAPI JWT Authentication & Authorization Middleware",
        category=AssetCategoryEnum.CODE_SNIPPET, domain="PROGRAMMING",
        content_payload="from fastapi import Depends, HTTPException... OAuth2Bearer token verification snippet",
        tags=["code", "fastapi", "jwt", "auth"], quality_score=94.0, reuse_count=16,
        revenue_enabled_usd=95000.0, profit_enabled_usd=85500.0, time_saved_hours_total=32.0
    ),
    ReusableAsset(
        asset_id="ast_ui_card_01", asset_name="Tailwind Glassmorphic Metric KPI Card Component",
        category=AssetCategoryEnum.UI_COMPONENT, domain="DESIGN",
        content_payload="React TSX component with gold pulse animation and dynamic trend indicators",
        tags=["ui", "react", "tailwind", "kpi"], quality_score=96.0, reuse_count=20,
        revenue_enabled_usd=78000.0, profit_enabled_usd=70200.0, time_saved_hours_total=25.0
    ),

    # QA CHECKLISTS & DEPLOYMENT GUIDES
    ReusableAsset(
        asset_id="ast_qa_sec_01", asset_name="SaaS Security & API Performance QA Checklist",
        category=AssetCategoryEnum.QA_TEST_CHECKLIST, domain="PROGRAMMING",
        content_payload="OWASP API Top 10 check, load testing, CORS validation, JWT expiration verification",
        tags=["qa", "security", "testing", "api"], quality_score=95.0, reuse_count=19,
        revenue_enabled_usd=110000.0, profit_enabled_usd=99000.0, time_saved_hours_total=38.0
    ),

    # NEGOTIATION & OBJECTION PLAYBOOKS
    ReusableAsset(
        asset_id="ast_neg_budget_01", asset_name="Low Budget Value Upsell Negotiation Playbook",
        category=AssetCategoryEnum.OBJECTION_HANDLING_PLAYBOOK, domain="MARKETING",
        content_payload="Objection handling script converting low budget logos into recurring branding retainers",
        tags=["negotiation", "sales", "upsell", "objection"], quality_score=92.0, reuse_count=12,
        revenue_enabled_usd=34000.0, profit_enabled_usd=30600.0, time_saved_hours_total=18.0
    ),
]


class KAREAssetLibrary:
    """Permanent Asset Library backing Code, Templates, Prompts, Design Assets, and QA Checklists."""

    def __init__(self):
        self._assets: Dict[str, ReusableAsset] = {}
        for a in INITIAL_REUSABLE_ASSETS:
            self._assets[a.asset_id] = a
        self._bundles: Dict[str, ProjectAssetBundle] = {}

    def get_asset(self, asset_id: str) -> Optional[ReusableAsset]:
        """Fetch reusable asset by ID."""
        return self._assets.get(asset_id)

    def get_all_assets(self) -> List[ReusableAsset]:
        """Return all registered reusable assets."""
        return list(self._assets.values())

    def search_assets(self, query: str = "", category: Optional[AssetCategoryEnum] = None) -> List[ReusableAsset]:
        """Search asset library by text query or category filter."""
        q_lower = query.lower().strip()
        results = []

        for asset in self._assets.values():
            if category and asset.category != category:
                continue
            if not q_lower:
                results.append(asset)
            else:
                matches_text = (
                    q_lower in asset.asset_name.lower() or
                    q_lower in asset.domain.lower() or
                    any(q_lower in tag.lower() for tag in asset.tags)
                )
                if matches_text:
                    results.append(asset)

        return sorted(results, key=lambda a: (a.reuse_count, a.quality_score), reverse=True)

    def register_asset(self, asset: ReusableAsset) -> ReusableAsset:
        """Register a new reusable asset or update existing record."""
        self._assets[asset.asset_id] = asset
        logger.info("Registered reusable asset in KARE library", asset_id=asset.asset_id, name=asset.asset_name)
        return asset

    def record_asset_reuse(self, asset_id: str, revenue_usd: float, profit_usd: float, time_saved_hours: float = 2.0) -> Optional[ReusableAsset]:
        """Record reuse occurrence for an asset, updating reuse count, financial impact, and time saved."""
        asset = self.get_asset(asset_id)
        if not asset:
            return None

        asset.reuse_count += 1
        asset.revenue_enabled_usd = round(asset.revenue_enabled_usd + revenue_usd, 2)
        asset.profit_enabled_usd = round(asset.profit_enabled_usd + profit_usd, 2)
        asset.time_saved_hours_total = round(asset.time_saved_hours_total + time_saved_hours, 2)
        asset.quality_score = min(99.0, round(asset.quality_score + 0.2, 1))
        asset.last_reused_at = datetime.now(timezone.utc).isoformat()

        logger.info("Updated KARE asset reuse metrics", asset_id=asset_id, count=asset.reuse_count, time_saved=time_saved_hours)
        return asset

    def save_project_bundle(self, bundle: ProjectAssetBundle) -> ProjectAssetBundle:
        """Store a completed project asset bundle."""
        self._bundles[bundle.project_id] = bundle
        logger.info("Saved complete Project Asset Bundle in KARE library", project_id=bundle.project_id, title=bundle.project_title)
        return bundle

    def get_all_bundles(self) -> List[ProjectAssetBundle]:
        """Return all project asset bundles."""
        return list(self._bundles.values())


# Singleton Instance
kare_asset_library = KAREAssetLibrary()
