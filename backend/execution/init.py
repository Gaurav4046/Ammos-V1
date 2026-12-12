"""
AI Money Machine OS (AMMOS) v2 - Wave 5 Autonomous Task Execution Engine Initializer
Registers Wave 5 Execution Manager into DI Container and Lifecycle Manager.
"""

import structlog

from backend.core.container import container
from backend.core.module_lifecycle import lifecycle_manager
from backend.execution.manager import execution_manager, ExecutionManager

logger = structlog.get_logger("ammos.execution.init")


def setup_wave5_container() -> None:
    """Register Wave 5 Execution singletons into Service Container."""
    container.register_singleton(ExecutionManager, execution_manager)
    logger.info("Registered Wave 5 Execution singletons into Service Container")


def register_wave5_lifecycle() -> None:
    """Register Wave 5 components into Lifecycle Manager."""
    lifecycle_manager.register_module(execution_manager)
    logger.info("Registered Wave 5 components into Module Lifecycle Manager")


async def bootstrap_wave5() -> None:
    """Bootstrap complete Wave 5 Execution Layer."""
    logger.info("Bootstrapping AMMOS v2 Wave 5 Autonomous Task Execution Engine...")
    setup_wave5_container()
    register_wave5_lifecycle()
    await execution_manager.initialize()
    await execution_manager.start()
    logger.info("AMMOS v2 Wave 5 Autonomous Task Execution Engine bootstrapped successfully!")


async def shutdown_wave5() -> None:
    """Shutdown complete Wave 5 layer cleanly."""
    logger.info("Shutting down AMMOS v2 Wave 5 Autonomous Task Execution Engine...")
    await execution_manager.stop()
    logger.info("AMMOS v2 Wave 5 Autonomous Task Execution Engine shutdown complete.")
