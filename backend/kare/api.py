"""
AI Money Machine OS (AMMOS) v2 - Knowledge & Asset Reuse Engine API Router
FastAPI APIRouter exposing complete RESTful endpoints for Asset Library, Similarity Search,
Auto-Reuse Recommendations, Project Bundle Ingestion, and CEO Reuse Dashboard.
"""

from fastapi import APIRouter, HTTPException, Query, status
from typing import Optional, List, Dict, Any

from backend.kare.models import (
    ReusableAsset,
    ProjectAssetBundle,
    SimilaritySearchResult,
    AutoReuseRecommendation,
    CEOReuseDashboardData,
    AssetCategoryEnum
)
from backend.kare.manager import kare_manager

kare_router = APIRouter(prefix="/api/v2/kare", tags=["Knowledge & Asset Reuse Engine (KARE)"])


@kare_router.get(
    "/assets",
    response_model=List[ReusableAsset],
    status_code=status.HTTP_200_OK,
    summary="List, Search & Filter KARE Reusable Assets"
)
async def list_reusable_assets(
    q: Optional[str] = Query(None, description="Search query across asset name, tags, domain"),
    category: Optional[AssetCategoryEnum] = Query(None, description="Asset category filter")
):
    """Search and filter KARE permanent reusable asset library."""
    return kare_manager.library.search_assets(query=q or "", category=category)


@kare_router.get(
    "/assets/{asset_id}",
    response_model=ReusableAsset,
    status_code=status.HTTP_200_OK,
    summary="Get Reusable Asset Details"
)
async def get_reusable_asset(asset_id: str):
    """Fetch details of a single reusable asset."""
    asset = kare_manager.library.get_asset(asset_id)
    if not asset:
        raise HTTPException(status_code=404, detail=f"KARE asset '{asset_id}' not found")
    return asset


@kare_router.post(
    "/similarity/search",
    response_model=SimilaritySearchResult,
    status_code=status.HTTP_200_OK,
    summary="Search Historical Intelligence & Compute Similarity & Savings"
)
async def search_similarity_intelligence(
    title: str,
    description: str = "",
    category: str = "GENERAL",
    required_skills: Optional[List[str]] = None
):
    """Search historical project bundles & asset library, computing Similarity Score %, Reuse Score %, Time & Cost Saved."""
    return kare_manager.similarity_engine.search_similar_intelligence(
        title=title,
        description=description,
        required_skills=required_skills or [],
        category=category
    )


@kare_router.post(
    "/auto-reuse/recommend",
    response_model=AutoReuseRecommendation,
    status_code=status.HTTP_200_OK,
    summary="Synthesize Turnkey Auto-Reuse Asset Package"
)
async def generate_auto_reuse_recommendation(
    title: str,
    description: str = "",
    category: str = "GENERAL",
    required_skills: Optional[List[str]] = None
):
    """Synthesize turnkey asset reuse package (proposal, architecture, WBS, QA checklist, prompts, components)."""
    return kare_manager.auto_reuse_engine.generate_recommendations(
        title=title,
        description=description,
        required_skills=required_skills or [],
        category=category
    )


@kare_router.post(
    "/bundles/ingest",
    response_model=ProjectAssetBundle,
    status_code=status.HTTP_201_CREATED,
    summary="Ingest Completed Project 30+ Asset Bundle"
)
async def ingest_project_bundle(
    project_id: str,
    project_title: str,
    domain: str,
    stated_budget_usd: float,
    actual_profit_usd: float,
    time_taken_hours: float,
    required_capabilities: List[str],
    assets: Dict[str, Any]
):
    """Ingest completed project bundle and sync across Memory Layer, Knowledge Graph, and Capability Registry."""
    return kare_manager.ingest_completed_project_bundle(
        project_id=project_id,
        project_title=project_title,
        domain=domain,
        stated_budget_usd=stated_budget_usd,
        actual_profit_usd=actual_profit_usd,
        time_taken_hours=time_taken_hours,
        required_capabilities=required_capabilities,
        assets=assets
    )


@kare_router.get(
    "/ceo-dashboard",
    response_model=CEOReuseDashboardData,
    status_code=status.HTTP_200_OK,
    summary="Get Unified CEO Knowledge & Asset Reuse Dashboard Insights"
)
async def get_ceo_reuse_dashboard():
    """Fetch aggregated CEO Insights: Most Reused Assets, Most Valuable Templates, Top Revenue, Frequently Used Prompts, Top Workflows."""
    return kare_manager.generate_ceo_reuse_dashboard()
