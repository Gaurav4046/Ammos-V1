"""
AI Money Machine OS (AMMOS) v2 - Wave 6 Marketplace API Router
FastAPI APIRouter providing complete RESTful endpoints for Marketplace Connectors & Lead Acquisition.
"""

from fastapi import APIRouter, HTTPException, Query, status
from typing import Optional, List

from backend.marketplace.models import (
    NormalizedOpportunity,
    ConnectorStatus,
    ManualImportRequestSchema,
    CSVImportRequestSchema,
    MarketplaceFilterSchema,
    PaginatedMarketplaceResponse
)
from backend.marketplace.manager import marketplace_manager

marketplace_router = APIRouter(prefix="/api/v6/marketplace", tags=["Wave 6 Marketplace & Lead Acquisition Engine"])


@marketplace_router.post(
    "/connectors/{connector_id}/run",
    response_model=List[NormalizedOpportunity],
    status_code=status.HTTP_200_OK,
    summary="Run Specific Connector"
)
async def run_connector(connector_id: str):
    """Execute a single marketplace connector and ingest discovered leads."""
    conn = marketplace_manager.registry.get_connector(connector_id)
    if not conn:
        raise HTTPException(status_code=404, detail=f"Connector '{connector_id}' not found")
    return await marketplace_manager.run_connector(connector_id)


@marketplace_router.post(
    "/connectors/run-all",
    response_model=List[NormalizedOpportunity],
    status_code=status.HTTP_200_OK,
    summary="Run All Enabled Connectors"
)
async def run_all_connectors():
    """Execute all enabled marketplace connectors concurrently."""
    return await marketplace_manager.run_all_connectors()


@marketplace_router.get(
    "/connectors/status",
    response_model=List[ConnectorStatus],
    status_code=status.HTTP_200_OK,
    summary="Connector Status Overview"
)
async def get_connector_statuses():
    """Return status snapshots for all 17 registered connectors."""
    return marketplace_manager.registry.get_statuses()


@marketplace_router.get(
    "/connectors/health",
    status_code=status.HTTP_200_OK,
    summary="Connector Health Audit"
)
async def get_connector_health():
    """Return health audit for all connectors."""
    diag = marketplace_manager.diagnostics.get_full_diagnostics()
    return {
        "total_connectors": diag["total_connectors"],
        "healthy_connectors": diag["healthy_connectors"],
        "enabled_connectors": diag["enabled_connectors"]
    }


@marketplace_router.get(
    "/connectors/metrics",
    status_code=status.HTTP_200_OK,
    summary="Connector Diagnostics & Metrics"
)
async def get_connector_metrics():
    """Return detailed performance and latency metrics across all connectors."""
    return marketplace_manager.diagnostics.get_full_diagnostics()


@marketplace_router.post(
    "/connectors/{connector_id}/enable",
    status_code=status.HTTP_200_OK,
    summary="Enable Connector"
)
async def enable_connector(connector_id: str):
    """Enable a marketplace connector."""
    ok = marketplace_manager.registry.enable_connector(connector_id)
    if not ok:
        raise HTTPException(status_code=404, detail=f"Connector '{connector_id}' not found")
    return {"status": "SUCCESS", "message": f"Connector '{connector_id}' enabled."}


@marketplace_router.post(
    "/connectors/{connector_id}/disable",
    status_code=status.HTTP_200_OK,
    summary="Disable Connector"
)
async def disable_connector(connector_id: str):
    """Disable a marketplace connector."""
    ok = marketplace_manager.registry.disable_connector(connector_id)
    if not ok:
        raise HTTPException(status_code=404, detail=f"Connector '{connector_id}' not found")
    return {"status": "SUCCESS", "message": f"Connector '{connector_id}' disabled."}


@marketplace_router.post(
    "/import/manual",
    status_code=status.HTTP_201_CREATED,
    summary="Manual Lead Import"
)
async def manual_import_lead(schema: ManualImportRequestSchema):
    """Manually ingest a single lead into the pipeline."""
    lead = NormalizedOpportunity(
        source="MANUAL",
        provider=schema.provider or "manual_import",
        title=schema.title,
        description=schema.description,
        budget=schema.budget or 0.0,
        skills=schema.skills or [],
        category=schema.category or "GENERAL",
        raw_metadata=schema.metadata or {}
    )
    opp = await marketplace_manager.process_and_ingest_opportunity(lead)
    if not opp:
        raise HTTPException(status_code=400, detail="Lead rejected as spam or duplicate.")
    return {"status": "SUCCESS", "opportunity_id": opp.id}


@marketplace_router.post(
    "/import/csv",
    status_code=status.HTTP_201_CREATED,
    summary="Batch CSV Import"
)
async def csv_import_leads(schema: CSVImportRequestSchema):
    """Batch ingest leads from CSV data."""
    ingested = []
    for row in schema.csv_rows:
        lead = NormalizedOpportunity(
            source="FILE",
            provider=schema.provider or "csv_import",
            title=row.get("title", "CSV Lead"),
            description=row.get("description", "No description provided"),
            budget=float(row.get("budget", 0.0)),
            skills=row.get("skills", "").split(",") if isinstance(row.get("skills"), str) else row.get("skills", []),
            category=row.get("category", "GENERAL"),
            raw_metadata=row
        )
        opp = await marketplace_manager.process_and_ingest_opportunity(lead)
        if opp:
            ingested.append(opp.id)

    return {"status": "SUCCESS", "ingested_count": len(ingested), "opportunity_ids": ingested}


@marketplace_router.get(
    "/opportunities/search",
    response_model=PaginatedMarketplaceResponse,
    status_code=status.HTTP_200_OK,
    summary="Search Discovered Opportunities"
)
async def search_opportunities(
    q: Optional[str] = Query(None, description="Search term across title, description, skills"),
    provider: Optional[str] = Query(None, description="Provider filter"),
    category: Optional[str] = Query(None, description="Category filter"),
    min_budget: Optional[float] = Query(None, description="Minimum budget"),
    max_budget: Optional[float] = Query(None, description="Maximum budget"),
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(10, ge=1, le=100, description="Items per page"),
    sort_by: str = Query("discovery_time", description="Sort field"),
    order: str = Query("desc", description="Sort order ('asc' or 'desc')")
):
    """Search and paginate discovered opportunities."""
    filter_schema = MarketplaceFilterSchema(
        q=q,
        provider=provider,
        category=category,
        min_budget=min_budget,
        max_budget=max_budget
    )
    return marketplace_manager.repository.search_and_filter(
        filters=filter_schema,
        page=page,
        limit=limit,
        sort_by=sort_by,
        order=order
    )


@marketplace_router.get(
    "/opportunities/filter",
    response_model=PaginatedMarketplaceResponse,
    status_code=status.HTTP_200_OK,
    summary="Filter Discovered Opportunities"
)
async def filter_opportunities(
    provider: Optional[str] = Query(None),
    source: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    min_priority: Optional[float] = Query(None),
    max_risk: Optional[float] = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100)
):
    """Filter discovered opportunities by provider, source, category, priority, and risk."""
    filter_schema = MarketplaceFilterSchema(
        provider=provider,
        source=source,
        category=category,
        min_priority=min_priority,
        max_risk=max_risk
    )
    return marketplace_manager.repository.search_and_filter(
        filters=filter_schema,
        page=page,
        limit=limit
    )


@marketplace_router.post(
    "/refresh",
    response_model=List[NormalizedOpportunity],
    status_code=status.HTTP_200_OK,
    summary="Manual Global Refresh"
)
async def trigger_global_refresh():
    """Trigger a manual refresh across all enabled marketplace connectors."""
    return await marketplace_manager.run_all_connectors()


@marketplace_router.get(
    "/health",
    status_code=status.HTTP_200_OK,
    summary="Marketplace Engine Health Report"
)
async def get_marketplace_health():
    """Return health report for Marketplace Engine."""
    return marketplace_manager.get_health()
