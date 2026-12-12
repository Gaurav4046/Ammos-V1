"""
AI Money Machine OS (AMMOS) v2 - Module Lifecycle Framework
Defines standard lifecycle interfaces and manager for initialization, execution, and health reporting.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List
import structlog

logger = structlog.get_logger("ammos.lifecycle")


class IModuleLifecycle(ABC):
    """Abstract interface enforcing standardized lifecycle management on every system module."""

    @property
    @abstractmethod
    def module_name(self) -> str:
        """Return unique module identifier name."""
        pass

    @abstractmethod
    async def initialize(self) -> None:
        """Initialize resources, connections, and internal state."""
        pass

    @abstractmethod
    async def start(self) -> None:
        """Start active background workers, loops, or handlers."""
        pass

    @abstractmethod
    async def stop(self) -> None:
        """Stop background processes and cleanly release resources."""
        pass

    @abstractmethod
    def get_health(self) -> Dict[str, Any]:
        """Return structured module health status dictionary."""
        pass


class ModuleLifecycleManager:
    """Orchestrates initialization, startup, shutdown, and health checks across registered modules."""

    def __init__(self):
        self._modules: List[IModuleLifecycle] = []
        self._initialized: bool = False
        self._started: bool = False

    def register_module(self, module: IModuleLifecycle) -> None:
        """Register a module instance to be managed by the lifecycle manager."""
        if any(m.module_name == module.module_name for m in self._modules):
            logger.warning("Module already registered", module_name=module.module_name)
            return
        self._modules.append(module)
        logger.info("Module registered with lifecycle manager", module_name=module.module_name)

    async def initialize_all(self) -> None:
        """Initialize all registered modules in order of registration."""
        if self._initialized:
            return
        logger.info("Initializing all registered modules", count=len(self._modules))
        for module in self._modules:
            try:
                await module.initialize()
                logger.info("Module initialized successfully", module_name=module.module_name)
            except Exception as exc:
                logger.error("Failed to initialize module", module_name=module.module_name, error=str(exc))
                raise exc
        self._initialized = True

    async def start_all(self) -> None:
        """Start all registered modules."""
        if not self._initialized:
            await self.initialize_all()
        if self._started:
            return
        logger.info("Starting all registered modules", count=len(self._modules))
        for module in self._modules:
            try:
                await module.start()
                logger.info("Module started successfully", module_name=module.module_name)
            except Exception as exc:
                logger.error("Failed to start module", module_name=module.module_name, error=str(exc))
                raise exc
        self._started = True

    async def stop_all(self) -> None:
        """Stop all registered modules in reverse registration order."""
        if not self._started and not self._initialized:
            return
        logger.info("Stopping all registered modules in reverse order", count=len(self._modules))
        for module in reversed(self._modules):
            try:
                await module.stop()
                logger.info("Module stopped cleanly", module_name=module.module_name)
            except Exception as exc:
                logger.error("Error stopping module", module_name=module.module_name, error=str(exc))
        self._started = False
        self._initialized = False

    def get_aggregated_health(self) -> Dict[str, Any]:
        """Aggregate health statuses across all managed modules."""
        health_reports = {}
        all_healthy = True
        for module in self._modules:
            try:
                report = module.get_health()
                health_reports[module.module_name] = report
                if report.get("status") not in ("HEALTHY", "OK", "GREEN", "READY"):
                    all_healthy = False
            except Exception as exc:
                health_reports[module.module_name] = {"status": "UNHEALTHY", "error": str(exc)}
                all_healthy = False

        return {
            "status": "HEALTHY" if all_healthy else "DEGRADED",
            "module_count": len(self._modules),
            "modules": health_reports
        }


# Singleton Module Lifecycle Manager Instance
lifecycle_manager = ModuleLifecycleManager()
