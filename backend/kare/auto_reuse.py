"""
AI Money Machine OS (AMMOS) v2 - KARE Auto-Reuse Recommender
Produces turnkey asset recommendation packages (proposals, architecture, WBS, QA checklists, prompts, components).
"""

from typing import Dict, Any, List, Optional
import structlog

from backend.kare.models import AutoReuseRecommendation, AssetCategoryEnum
from backend.kare.asset_library import kare_asset_library
from backend.kare.similarity_engine import kare_similarity_engine

logger = structlog.get_logger("ammos.kare.auto_reuse")


class KAREAutoReuseEngine:
    """Turnkey Auto-Reuse Recommender Engine."""

    def generate_recommendations(
        self,
        title: str,
        description: str = "",
        required_skills: Optional[List[str]] = None,
        category: str = "GENERAL"
    ) -> AutoReuseRecommendation:
        """Synthesize turnkey asset reuse recommendations based on similarity search results."""
        sim_res = kare_similarity_engine.search_similar_intelligence(
            title=title,
            description=description,
            required_skills=required_skills,
            category=category
        )

        assets = kare_asset_library.get_all_assets()

        # Match specific asset categories
        prop_matches = [a.asset_id for a in assets if a.category == AssetCategoryEnum.PROPOSAL_TEMPLATE]
        arch_matches = [a.asset_id for a in assets if a.category == AssetCategoryEnum.ARCHITECTURE_BLUEPRINT]
        qa_matches = [a.asset_id for a in assets if a.category == AssetCategoryEnum.QA_TEST_CHECKLIST]
        prompt_matches = [a.asset_id for a in assets if a.category == AssetCategoryEnum.PROMPT_TEMPLATE]
        code_matches = [a.asset_id for a in assets if a.category in [AssetCategoryEnum.CODE_SNIPPET, AssetCategoryEnum.UI_COMPONENT]]
        design_matches = [a.asset_id for a in assets if a.category in [AssetCategoryEnum.DESIGN_TEMPLATE, AssetCategoryEnum.BRAND_IDENTITY_PACK]]

        rec = AutoReuseRecommendation(
            project_title=title,
            recommended_proposal_template_id=prop_matches[0] if prop_matches else None,
            recommended_architecture_id=arch_matches[0] if arch_matches else None,
            recommended_timeline_wbs_id="wbs_turnkey_schedule_14d",
            recommended_qa_checklist_id=qa_matches[0] if qa_matches else None,
            recommended_prompt_ids=prompt_matches[:2],
            recommended_code_component_ids=code_matches[:2],
            recommended_design_asset_ids=design_matches[:2],
            estimated_turnaround_reduction_pct=min(75.0, max(40.0, sim_res.overall_similarity_score * 0.8)),
            recommendation_summary=(
                f"Project '{title}' matched historical precedents ({sim_res.overall_similarity_score}% similarity). "
                f"Recommending {len(prompt_matches[:2]) + len(code_matches[:2])} turnkey code/prompt assets. "
                f"Estimated delivery turnaround time reduced by {sim_res.estimated_time_saved_hours} hours (${sim_res.estimated_cost_saved_usd} saved)."
            )
        )

        logger.info(
            "Synthesized KARE Auto-Reuse recommendations",
            title=title,
            similarity=sim_res.overall_similarity_score,
            prompts_count=len(rec.recommended_prompt_ids),
            components_count=len(rec.recommended_code_component_ids)
        )
        return rec


# Singleton Instance
kare_auto_reuse_engine = KAREAutoReuseEngine()
