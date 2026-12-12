"""
AI Money Machine OS (AMMOS) v2 - Wave 1 Foundation Initializer & Orchestrator
Registers Wave 1 foundation components into the Service Container and Lifecycle Manager.
"""

import structlog

from backend.core.config_v2 import wave1_settings, Wave1Settings
from backend.core.module_lifecycle import lifecycle_manager
from backend.core.container import container
from backend.core.event_bus import event_bus, EventBus
from backend.core.agent_registry import agent_registry, AgentRegistry
from backend.core.memory_layer import memory_layer, MemoryLayerManager
from backend.core.queue_foundation import queue_foundation, QueueFoundation
from backend.core.health_monitor import health_monitor, HealthMonitor
from backend.core.master_brain import master_brain, MasterBrain

logger = structlog.get_logger("ammos.wave1")


def setup_wave1_container() -> None:
    """Register all Wave 1 singletons into the Dependency Injection container."""
    container.register_singleton(Wave1Settings, wave1_settings)
    container.register_singleton(EventBus, event_bus)
    container.register_singleton(AgentRegistry, agent_registry)
    container.register_singleton(MemoryLayerManager, memory_layer)
    container.register_singleton(QueueFoundation, queue_foundation)
    container.register_singleton(HealthMonitor, health_monitor)
    container.register_singleton(MasterBrain, master_brain)
    logger.info("Registered Wave 1 foundation singletons into Service Container")


def register_wave1_lifecycle() -> None:
    """Register all Wave 1 components into the Lifecycle Manager in optimal startup order."""
    lifecycle_manager.register_module(event_bus)
    lifecycle_manager.register_module(agent_registry)
    lifecycle_manager.register_module(memory_layer)
    lifecycle_manager.register_module(queue_foundation)
    lifecycle_manager.register_module(health_monitor)
    lifecycle_manager.register_module(master_brain)
    logger.info("Registered Wave 1 components into Module Lifecycle Manager")


async def bootstrap_wave1() -> None:
    """Bootstrap complete Wave 1 foundation layer (DI Container + Lifecycle Startup)."""
    logger.info("Bootstrapping AMMOS v2 Wave 1 Foundation Layer...")
    setup_wave1_container()
    register_wave1_lifecycle()
    await lifecycle_manager.initialize_all()
    await lifecycle_manager.start_all()
    logger.info("AMMOS v2 Wave 1 Foundation Layer bootstrapped successfully!")


async def shutdown_wave1() -> None:
    """Shutdown complete Wave 1 foundation layer cleanly."""
    logger.info("Shutting down AMMOS v2 Wave 1 Foundation Layer...")
    await lifecycle_manager.stop_all()
    logger.info("AMMOS v2 Wave 1 Foundation Layer shutdown complete.")
