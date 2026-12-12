"""
AI Money Machine OS (AMMOS) - FastAPI Application Factory
Version: 1.1
Mounts CORS middleware, health routes, /api/v1 router, RevOps router, Acquisition router, Delivery router, CEO router, and global exception handlers.
"""

from fastapi import FastAPI, Request, Depends
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime

from backend.config import settings
from backend.lifecycle import lifespan
from backend.health import health_router
from backend.api.v1.router import v1_router
from backend.execution.websocket import ws_router
from backend.exceptions import AMMOSBaseException
from backend.logging import get_correlation_id
from backend.middleware.authentication import get_current_user_context
from backend.middleware.authorization import require_permissions
from backend.middleware.rate_limit import SimpleRateLimiterMiddleware
from backend.middleware.error_handler import global_exception_handler
from backend.permissions.roles import PermissionCode


def create_app() -> FastAPI:
    """Canonical FastAPI application factory for AMMOS V1."""
    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        description="Enterprise Operating System for AI-driven business automation",
        lifespan=lifespan,
        docs_url="/docs" if settings.ENVIRONMENT.value != "production" else None,
        redoc_url="/redoc" if settings.ENVIRONMENT.value != "production" else None,
    )

    # CORS Middleware Setup (strict origins, never wildcard with credentials)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.ALLOWED_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Rate Limiting Middleware (returns JSONResponse 429 cleanly)
    app.add_middleware(SimpleRateLimiterMiddleware, requests_per_minute=180)

    # Global Exception Handler for AMMOS Standard Exceptions (must precede Exception handler)
    @app.exception_handler(AMMOSBaseException)
    async def ammos_exception_handler(request: Request, exc: AMMOSBaseException):
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error_id": exc.error_id,
                "category": exc.category.value,
                "message": exc.message,
                "correlation_id": get_correlation_id(),
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "retry_guidance": exc.retry_guidance,
                "details": exc.details,
            },
        )

    # Fallback handler only for truly unexpected unhandled exceptions
    app.add_exception_handler(Exception, global_exception_handler)

    # Public Health & Auth/Webhook Entrypoints + WebSocket Gateway
    app.include_router(health_router)
    app.include_router(v1_router)
    app.include_router(ws_router)

    # Protected Domain Routers (consistent JWT + Level 7 RBAC enforcement)
    auth_dep = [Depends(get_current_user_context)]

    from backend.opportunity.api import opportunity_router
    app.include_router(opportunity_router, dependencies=[Depends(require_permissions([PermissionCode.RESEARCH_READ]))])

    from backend.requirement.api import requirement_router
    app.include_router(requirement_router, dependencies=[Depends(require_permissions([PermissionCode.RESEARCH_READ]))])

    from backend.proposal.api import proposal_router
    app.include_router(proposal_router, dependencies=[Depends(require_permissions([PermissionCode.PRODUCT_READ]))])

    from backend.execution.api import execution_router
    app.include_router(execution_router, dependencies=[Depends(require_permissions([PermissionCode.WORKFLOW_READ]))])

    from backend.marketplace.api import marketplace_router
    app.include_router(marketplace_router, dependencies=[Depends(require_permissions([PermissionCode.RESEARCH_READ]))])

    from backend.revops.api import router as revops_router
    app.include_router(revops_router, dependencies=[Depends(require_permissions([PermissionCode.FINANCE_READ]))])

    from backend.acquisition.api import router as acquisition_router
    app.include_router(acquisition_router, dependencies=[Depends(require_permissions([PermissionCode.RESEARCH_READ]))])

    from backend.delivery.api import router as delivery_router
    app.include_router(delivery_router, dependencies=[Depends(require_permissions([PermissionCode.PRODUCT_READ]))])

    from backend.ceo.api import router as ceo_router
    app.include_router(ceo_router, dependencies=[Depends(require_permissions([PermissionCode.EXEC_READ]))])

    from backend.capability.api import capability_router
    app.include_router(capability_router, dependencies=auth_dep)

    from backend.kare.api import kare_router
    app.include_router(kare_router, dependencies=auth_dep)

    return app


# Master FastAPI app instance
app = create_app()
