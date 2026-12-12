"""
AI Money Machine OS (AMMOS) v2 - Dependency Injection Framework
Provides type-safe singleton and factory dependency resolution for core system components.
"""

from typing import Dict, Type, Any, Callable, TypeVar, Optional
import structlog

logger = structlog.get_logger("ammos.container")

T = TypeVar("T")


class ServiceContainer:
    """Dependency Injection container storing singleton instances and factory bindings."""

    def __init__(self):
        self._singletons: Dict[Type[Any], Any] = {}
        self._factories: Dict[Type[Any], Callable[[], Any]] = {}

    def register_singleton(self, service_type: Type[T], instance: T) -> None:
        """Register an existing singleton instance for a given type or interface."""
        self._singletons[service_type] = instance
        logger.debug("Registered singleton service", service_type=service_type.__name__)

    def register_factory(self, service_type: Type[T], factory: Callable[[], T]) -> None:
        """Register a factory callable to produce instances of a given type."""
        self._factories[service_type] = factory
        logger.debug("Registered factory service", service_type=service_type.__name__)

    def resolve(self, service_type: Type[T]) -> T:
        """Resolve an instance for the given service type."""
        if service_type in self._singletons:
            return self._singletons[service_type]
        if service_type in self._factories:
            return self._factories[service_type]()
        raise KeyError(f"No registration found for service type: {service_type.__name__}")

    def try_resolve(self, service_type: Type[T]) -> Optional[T]:
        """Try resolving a service type, returning None if not registered."""
        try:
            return self.resolve(service_type)
        except KeyError:
            return None

    def reset(self) -> None:
        """Clear all registered singletons and factories (primarily for test isolation)."""
        self._singletons.clear()
        self._factories.clear()
        logger.debug("Service container reset cleanly")


# Global Dependency Injection Container Singleton
container = ServiceContainer()
