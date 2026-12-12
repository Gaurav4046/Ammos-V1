"""
AI Money Machine OS (AMMOS) v2 - Wave 3 Requirement Intelligence Initializer
Registers Wave 3 Requirement Manager into DI Container and Lifecycle Manager.
"""

import structlog

from backend.core.container import container
from backend.core.module_lifecycle import lifecycle_manager
from backend.requirement.manager import requirement_manager, RequirementManager

logger = structlog.get_logger("ammos.requirement.init")


def setup_wave3_container() -> None:
    """Register Wave 3 Requirement singletons into Service Container."""
    container.register_singleton(RequirementManager, requirement_manager)
    logger.info("Registered Wave 3 Requirement singletons into Service Container")


def register_wave3_lifecycle() -> None:
    """Register Wave 3 components into Lifecycle Manager."""
    lifecycle_manager.register_module(requirement_manager)
    logger.info("Registered Wave 3 components into Module Lifecycle Manager")


async def bootstrap_wave3() -> None:
    """Bootstrap complete Wave 3 Requirement Layer."""
    logger.info("Bootstrapping AMMOS v2 Wave 3 Requirement Intelligence Engine...")
    setup_wave3_container()
    register_wave3_lifecycle()
    await requirement_manager.initialize()
    await requirement_manager.start()
    logger.info("AMMOS v2 Wave 3 Requirement Intelligence Engine bootstrapped successfully!")


async def shutdown_wave3() -> None:
    """Shutdown complete Wave 3 layer cleanly."""
    logger.info("Shutting down AMMOS v2 Wave 3 Requirement Intelligence Engine...")
    await requirement_manager.stop()
    logger.info("AMMOS v2 Wave 3 Requirement Intelligence Engine shutdown complete.")
