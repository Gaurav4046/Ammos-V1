"""
AI Money Machine OS (AMMOS) v2 - Capability Intelligence Engine API Router
FastAPI APIRouter exposing complete RESTful endpoints for Capability Profiles,
Learning Engine Decisions, Market Intelligence, Resource Planning, and CEO Dashboard.
"""

from fastapi import APIRouter, HTTPException, Query, status
from typing import Optional, List, Dict, Any

from backend.capability.models import (
    CapabilityProfile,
    ProjectCapabilityMetricRecord,
    LearningRecommendation,
    ResourceWorkloadState,
    MarketIntelligenceSummary,
    CEOCapabilityDashboardData
)
from backend.capability.manager import capability_intelligence_manager

capability_router = APIRouter(prefix="/api/v2/capability", tags=["Capability Intelligence Engine (CIE)"])


@capability_router.get(
    "/profiles",
    response_model=List[CapabilityProfile],
    status_code=status.HTTP_200_OK,
    summary="List Permanent Capability Profiles"
)
async def list_capability_profiles():
    """Fetch all permanent capability profiles."""
    return capability_intelligence_manager.registry.get_all_profiles()


@capability_router.get(
    "/profiles/{capability_name}",
    response_model=CapabilityProfile,
    status_code=status.HTTP_200_OK,
    summary="Get Capability Profile Details"
)
async def get_capability_profile(capability_name: str):
    """Fetch capability profile by skill name."""
    profile = capability_intelligence_manager.registry.get_profile(capability_name)
    if not profile:
        raise HTTPException(status_code=404, detail=f"Capability profile '{capability_name}' not found")
    return profile


@capability_router.post(
    "/learning/evaluate",
    response_model=LearningRecommendation,
    status_code=status.HTTP_200_OK,
    summary="Evaluate Learning Engine ROI Decision"
)
async def evaluate_learning_decision(
    capability_name: str,
    market_demand_score: float = Query(85.0, ge=0, le=100),
    estimated_project_value_usd: float = Query(1500.0, ge=0)
):
    """Evaluate learning ROI for a low-confidence capability and synthesize 5 actions (LEARN, IGNORE, PARTNER, BUY_TOOL, HIRE)."""
    return capability_intelligence_manager.learning_engine.evaluate_learning_opportunity(
        capability_name=capability_name,
        market_demand_score=market_demand_score,
        estimated_project_value_usd=estimated_project_value_usd
    )


@capability_router.get(
    "/market-intelligence",
    response_model=MarketIntelligenceSummary,
    status_code=status.HTTP_200_OK,
    summary="Get Market Intelligence Trends"
)
async def get_market_intelligence():
    """Fetch market demand signals, emerging skills, declining skills, and high profit niches."""
    return capability_intelligence_manager.market_intelligence.analyze_market_trends()


@capability_router.get(
    "/resource-plan",
    response_model=ResourceWorkloadState,
    status_code=status.HTTP_200_OK,
    summary="Get Resource Planner Workload State"
)
async def get_resource_plan(
    estimated_delivery_hours: float = Query(4.0, ge=0),
    active_projects_count: int = Query(2, ge=0)
):
    """Evaluate real-time capacity, agent availability, human expert availability, and deadline feasibility."""
    return capability_intelligence_manager.resource_planner.evaluate_resource_capacity(
        estimated_delivery_hours=estimated_delivery_hours,
        active_projects_count=active_projects_count
    )


@capability_router.get(
    "/ceo-dashboard",
    response_model=CEOCapabilityDashboardData,
    status_code=status.HTTP_200_OK,
    summary="Get Unified CEO Capability Dashboard Insights"
)
async def get_ceo_capability_dashboard():
    """Fetch aggregated CEO Insights: Top Skills, Weak Skills, Skills Worth Learning, Highest ROI, Revenue/Profit by Capability."""
    return capability_intelligence_manager.generate_ceo_dashboard()


@capability_router.post(
    "/feedback/project-completed",
    response_model=CapabilityProfile,
    status_code=status.HTTP_200_OK,
    summary="Record Project Completion Capability Evolution"
)
async def record_project_completion_feedback(
    capability_name: str,
    revenue_usd: float,
    profit_usd: float,
    client_rating: float = 5.0,
    templates_added: int = 1,
    prompts_added: int = 2
):
    """Trigger post-project completion feedback loop to evolve capability confidence, automation %, and asset counts."""
    return capability_intelligence_manager.registry.record_project_completion(
        capability_name=capability_name,
        revenue_usd=revenue_usd,
        profit_usd=profit_usd,
        client_rating=client_rating,
        templates_added=templates_added,
        prompts_added=prompts_added
    )
