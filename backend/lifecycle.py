"""
AI Money Machine OS (AMMOS) - Application Resource Lifecycle Manager
Version: 1.0
Handles async startup resource initialization and graceful shutdown cleanup hooks.
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from backend.logging import logger, setup_logging
from backend.config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    FastAPI lifespan manager for async resource setup and teardown.
    Executed automatically during application startup and shutdown.
    """
    # --- STARTUP HOOKS ---
    setup_logging()
    logger.info(
        "Application startup sequence initiated",
        app_name=settings.APP_NAME,
        version=settings.APP_VERSION,
        environment=settings.ENVIRONMENT.value,
    )

    from backend.core.wave1_init import bootstrap_wave1, shutdown_wave1
    from backend.opportunity.init import bootstrap_wave2, shutdown_wave2
    from backend.requirement.init import bootstrap_wave3, shutdown_wave3
    from backend.proposal.init import bootstrap_wave4, shutdown_wave4
    from backend.execution.init import bootstrap_wave5, shutdown_wave5
    from backend.marketplace.init import bootstrap_wave6, shutdown_wave6
    from backend.events.workflow_subscribers import register_workflow_subscribers

    await bootstrap_wave1()
    await bootstrap_wave2()
    await bootstrap_wave3()
    await bootstrap_wave4()
    await bootstrap_wave5()
    await bootstrap_wave6()

    # Bind end-to-end workflow subscribers
    register_workflow_subscribers()

    # Best-effort startup identity schema parity check (non-fatal when DB is offline in local unit tests)
    try:
        import asyncio
        from backend.database import ensure_identity_schema_parity
        await asyncio.wait_for(ensure_identity_schema_parity(), timeout=2.0)
    except Exception as exc:
        logger.debug("Deferred startup identity schema parity check", reason=type(exc).__name__)

    logger.info("Application startup sequence completed successfully")

    yield

    # --- SHUTDOWN HOOKS ---
    logger.info("Application shutdown sequence initiated")

    await shutdown_wave6()
    await shutdown_wave5()
    await shutdown_wave4()
    await shutdown_wave3()
    await shutdown_wave2()
    await shutdown_wave1()

    logger.info("Application shutdown completed cleanly")
