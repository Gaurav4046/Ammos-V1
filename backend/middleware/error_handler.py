"""
YDB AI Agency OS — Production Global Error Handler Middleware
Catches unhandled 500 exceptions, logs structured error traces, and dispatches urgent alerts to Telegram Command Center.
"""

import re
from fastapi import Request, status
from fastapi.responses import JSONResponse
from backend.logging import logger, get_correlation_id
from backend.integrations.telegram_bot import telegram_bot


def _redact_sensitive_text(raw: str) -> str:
    """Strip inline URL passwords or bot/bearer tokens from error text before logging or alerting."""
    sanitized = re.sub(r"://([^:@/\s]+):([^@/\s]+)@", r"://\1:***@", raw or "")
    sanitized = re.sub(r"bot\d+:[A-Za-z0-9_-]{20,}", "bot***", sanitized)
    return sanitized


async def global_exception_handler(request: Request, exc: Exception):
    """Catch unhandled application exceptions, log structured correlation ID, and alert Telegram if configured."""
    corr_id = get_correlation_id()
    error_msg = _redact_sensitive_text(str(exc))
    path = request.url.path
    method = request.method

    logger.error(
        "Unhandled internal server error caught",
        path=path,
        method=method,
        error=error_msg,
        correlation_id=corr_id,
    )

    telegram_dispatched = False
    try:
        alert_summary = (
            f"🚨 *CRITICAL SYSTEM EXCEPTION (500)*\n"
            f"Path: `{method} {path}`\n"
            f"Correlation ID: `{corr_id}`\n\n"
            f"*Error Trace:*\n`{error_msg[:300]}`"
        )
        msg_id = await telegram_bot.send_interactive_card(
            title="SYSTEM EXCEPTION ALERT",
            summary=alert_summary,
            entity_type="SYSTEM_ERROR",
            entity_id=corr_id,
        )
        telegram_dispatched = bool(msg_id and msg_id not in ("NOT_CONFIGURED", "DELIVERY_FAILED"))
    except Exception as telegram_exc:
        logger.warning("Could not dispatch Telegram error alert", error=str(telegram_exc))

    msg = (
        "An internal server error occurred. The incident has been logged and dispatched to Telegram Command Center."
        if telegram_dispatched
        else "An internal server error occurred. The incident has been logged."
    )
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error_code": "INTERNAL_SERVER_ERROR",
            "message": msg,
            "correlation_id": corr_id,
        },
    )
