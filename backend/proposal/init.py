"""
AI Money Machine OS (AMMOS) v2 - Wave 4 Proposal Initializer
Registers Wave 4 Proposal Manager into DI Container and Lifecycle Manager.
"""

import structlog

from backend.core.container import container
from backend.core.module_lifecycle import lifecycle_manager
from backend.proposal.manager import proposal_manager, ProposalManager

logger = structlog.get_logger("ammos.proposal.init")


def setup_wave4_container() -> None:
    """Register Wave 4 Proposal singletons into Service Container."""
    container.register_singleton(ProposalManager, proposal_manager)
    logger.info("Registered Wave 4 Proposal singletons into Service Container")


def register_wave4_lifecycle() -> None:
    """Register Wave 4 components into Lifecycle Manager."""
    lifecycle_manager.register_module(proposal_manager)
    logger.info("Registered Wave 4 components into Module Lifecycle Manager")


async def bootstrap_wave4() -> None:
    """Bootstrap complete Wave 4 Proposal Layer."""
    logger.info("Bootstrapping AMMOS v2 Wave 4 Proposal & Client Acquisition Engine...")
    setup_wave4_container()
    register_wave4_lifecycle()
    await proposal_manager.initialize()
    await proposal_manager.start()
    logger.info("AMMOS v2 Wave 4 Proposal & Client Acquisition Engine bootstrapped successfully!")


async def shutdown_wave4() -> None:
    """Shutdown complete Wave 4 layer cleanly."""
    logger.info("Shutting down AMMOS v2 Wave 4 Proposal & Client Acquisition Engine...")
    await proposal_manager.stop()
    logger.info("AMMOS v2 Wave 4 Proposal & Client Acquisition Engine shutdown complete.")
