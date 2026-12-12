"""
AI Money Machine OS (AMMOS) - Structured Logging Module
Version: 1.0
Implements structured JSON logging with ContextVar Correlation ID propagation.
"""

import logging
import sys
from contextvars import ContextVar
from typing import Any, Dict
import structlog
from backend.config import settings

# ContextVar to maintain Correlation ID across async requests
correlation_id_ctx: ContextVar[str] = ContextVar("correlation_id", default="none")


def get_correlation_id() -> str:
    """Retrieve the correlation ID for the current async execution context."""
    return correlation_id_ctx.get()


def set_correlation_id(corr_id: str) -> None:
    """Set the correlation ID for the current async execution context."""
    correlation_id_ctx.set(corr_id)


def add_correlation_id(logger: Any, method_name: str, event_dict: Dict[str, Any]) -> Dict[str, Any]:
    """Structlog processor to inject correlation_id into every log entry."""
    event_dict["correlation_id"] = get_correlation_id()
    event_dict["environment"] = settings.ENVIRONMENT.value
    event_dict["app_name"] = settings.APP_NAME
    return event_dict


def setup_logging() -> None:
    """Initialize structured JSON logging for standard library and structlog."""
    log_level = getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO)

    # Configure standard library logging handler
    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=log_level,
    )

    # Structlog processor pipeline
    processors = [
        structlog.contextvars.merge_contextvars,
        structlog.stdlib.add_log_level,
        structlog.stdlib.add_logger_name,
        structlog.processors.TimeStamper(fmt="iso"),
        add_correlation_id,
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.JSONRenderer(),
    ]

    structlog.configure(
        processors=processors,
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )


# Exported logger factory
logger = structlog.get_logger("ammos")
