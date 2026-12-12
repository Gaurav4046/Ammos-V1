"""
AI Money Machine OS (AMMOS) v2 - Wave 6 Marketplace Initializer
Registers Wave 6 Marketplace Integration Manager into DI Container and Lifecycle Manager.
"""

import structlog

from backend.core.container import container
from backend.core.module_lifecycle import lifecycle_manager
from backend.marketplace.manager import marketplace_manager, MarketplaceIntegrationManager

logger = structlog.get_logger("ammos.marketplace.init")


def setup_wave6_container() -> None:
    """Register Wave 6 Marketplace singletons into Service Container."""
    container.register_singleton(MarketplaceIntegrationManager, marketplace_manager)
    logger.info("Registered Wave 6 Marketplace singletons into Service Container")


def register_wave6_lifecycle() -> None:
    """Register Wave 6 components into Lifecycle Manager."""
    lifecycle_manager.register_module(marketplace_manager)
    logger.info("Registered Wave 6 components into Module Lifecycle Manager")


async def bootstrap_wave6() -> None:
    """Bootstrap complete Wave 6 Marketplace Layer."""
    logger.info("Bootstrapping AMMOS v2 Wave 6 Marketplace & Lead Acquisition Layer...")
    setup_wave6_container()
    register_wave6_lifecycle()
    await marketplace_manager.initialize()
    await marketplace_manager.start()
    logger.info("AMMOS v2 Wave 6 Marketplace & Lead Acquisition Layer bootstrapped successfully!")


async def shutdown_wave6() -> None:
    """Shutdown complete Wave 6 layer cleanly."""
    logger.info("Shutting down AMMOS v2 Wave 6 Marketplace & Lead Acquisition Layer...")
    await marketplace_manager.stop()
    logger.info("AMMOS v2 Wave 6 Marketplace & Lead Acquisition Layer shutdown complete.")
