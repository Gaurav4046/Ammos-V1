"""
AI Money Machine OS (AMMOS) v2 - Wave 2 Opportunity Intelligence Initializer
Registers Wave 2 Opportunity Manager into DI Container and Lifecycle Manager.
"""

import structlog

from backend.core.container import container
from backend.core.module_lifecycle import lifecycle_manager
from backend.opportunity.manager import opportunity_manager, OpportunityManager

logger = structlog.get_logger("ammos.opportunity.init")


def setup_wave2_container() -> None:
    """Register Wave 2 Opportunity singletons into Service Container."""
    container.register_singleton(OpportunityManager, opportunity_manager)
    logger.info("Registered Wave 2 Opportunity singletons into Service Container")


def register_wave2_lifecycle() -> None:
    """Register Wave 2 components into Lifecycle Manager."""
    lifecycle_manager.register_module(opportunity_manager)
    logger.info("Registered Wave 2 components into Module Lifecycle Manager")


async def bootstrap_wave2() -> None:
    """Bootstrap complete Wave 2 Opportunity Layer."""
    logger.info("Bootstrapping AMMOS v2 Wave 2 Opportunity Intelligence Engine...")
    setup_wave2_container()
    register_wave2_lifecycle()
    await opportunity_manager.initialize()
    await opportunity_manager.start()
    logger.info("AMMOS v2 Wave 2 Opportunity Intelligence Engine bootstrapped successfully!")


async def shutdown_wave2() -> None:
    """Shutdown complete Wave 2 layer cleanly."""
    logger.info("Shutting down AMMOS v2 Wave 2 Opportunity Intelligence Engine...")
    await opportunity_manager.stop()
    logger.info("AMMOS v2 Wave 2 Opportunity Intelligence Engine shutdown complete.")
