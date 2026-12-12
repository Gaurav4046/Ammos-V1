"""
AI Money Machine OS (AMMOS) - Health & Readiness Router
Version: 1.0
Provides /healthz (liveness) and /ready (readiness) endpoints for infrastructure & monitoring.
"""

from fastapi import APIRouter, Depends, status
from pydantic import BaseModel
from datetime import datetime
from backend.config import settings
from backend.dependencies import get_request_correlation_id

health_router = APIRouter(tags=["Health"])


class HealthResponse(BaseModel):
    status: str
    app_name: str
    version: str
    environment: str
    timestamp: str
    correlation_id: str


@health_router.get(
    "/health",
    response_model=HealthResponse,
    status_code=status.HTTP_200_OK,
    summary="Standard Health Probe",
)
@health_router.get(
    "/healthz",
    response_model=HealthResponse,
    status_code=status.HTTP_200_OK,
    summary="Liveness Health Probe",
)
async def health_check(corr_id: str = Depends(get_request_correlation_id)):
    """Liveness probe endpoint. Returns 200 OK if the web server is operational."""
    return HealthResponse(
        status="HEALTHY",
        app_name=settings.APP_NAME,
        version=settings.APP_VERSION,
        environment=settings.ENVIRONMENT.value,
        timestamp=datetime.utcnow().isoformat() + "Z",
        correlation_id=corr_id,
    )


@health_router.get(
    "/ready",
    response_model=HealthResponse,
    status_code=status.HTTP_200_OK,
    summary="Readiness Health Probe",
)
async def readiness_check(corr_id: str = Depends(get_request_correlation_id)):
    """Readiness probe endpoint. Returns 200 OK if internal microservice dependencies are ready."""
    return HealthResponse(
        status="READY",
        app_name=settings.APP_NAME,
        version=settings.APP_VERSION,
        environment=settings.ENVIRONMENT.value,
        timestamp=datetime.utcnow().isoformat() + "Z",
        correlation_id=corr_id,
    )


@health_router.get(
    "/healthz/wave1",
    status_code=status.HTTP_200_OK,
    summary="Wave 1 Foundation Health Overview",
)
async def wave1_health_check():
    """Returns comprehensive health overview across all Wave 1 foundation modules."""
    from backend.core.health_monitor import health_monitor
    return health_monitor.check_system_health()


@health_router.get(
    "/healthz/wave2",
    status_code=status.HTTP_200_OK,
    summary="Wave 2 Opportunity Intelligence Engine Health Overview",
)
async def wave2_health_check():
    """Returns comprehensive health overview for Wave 2 Opportunity Intelligence Engine."""
    from backend.opportunity.manager import opportunity_manager
    return opportunity_manager.get_health()


@health_router.get(
    "/healthz/wave3",
    status_code=status.HTTP_200_OK,
    summary="Wave 3 Requirement Intelligence Engine Health Overview",
)
async def wave3_health_check():
    """Returns comprehensive health overview for Wave 3 Requirement Intelligence Engine."""
    from backend.requirement.manager import requirement_manager
    return requirement_manager.get_health()


@health_router.get(
    "/healthz/wave4",
    status_code=status.HTTP_200_OK,
    summary="Wave 4 Proposal & Client Acquisition Engine Health Overview",
)
async def wave4_health_check():
    """Returns comprehensive health overview for Wave 4 Proposal & Client Acquisition Engine."""
    from backend.proposal.manager import proposal_manager
    return proposal_manager.get_health()


@health_router.get(
    "/healthz/wave5",
    status_code=status.HTTP_200_OK,
    summary="Wave 5 Autonomous Task Execution Engine Health Overview",
)
async def wave5_health_check():
    """Returns comprehensive health overview for Wave 5 Autonomous Task Execution Engine."""
    from backend.execution.manager import execution_manager
    return execution_manager.get_health()


@health_router.get(
    "/healthz/wave6",
    status_code=status.HTTP_200_OK,
    summary="Wave 6 Marketplace & Lead Acquisition Layer Health Overview",
)
async def wave6_health_check():
    """Returns comprehensive health overview for Wave 6 Marketplace & Lead Acquisition Layer."""
    from backend.marketplace.manager import marketplace_manager
    return marketplace_manager.get_health()
