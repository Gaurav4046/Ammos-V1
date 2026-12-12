"""
YDB AI Agency OS — Production Global Error Handler Middleware
Catches unhandled 500 exceptions, logs structured error traces, and dispatches urgent alerts to Telegram Command Center.
"""

from fastapi import Request, status
from fastapi.responses import JSONResponse
from backend.logging import logger, get_correlation_id
from backend.integrations.telegram_bot import telegram_bot


async def global_exception_handler(request: Request, exc: Exception):
    """Catch unhandled application exceptions, log structured correlation ID, and alert Telegram."""
    corr_id = get_correlation_id()
    error_msg = str(exc)
    path = request.url.path
    method = request.method

    logger.error(
        "Unhandled internal server error caught",
        path=path,
        method=method,
        error=error_msg,
        correlation_id=corr_id,
        exc_info=exc,
    )

    # Dispatch urgent alert to Telegram Command Center
    try:
        alert_summary = (
            f"🚨 *CRITICAL SYSTEM EXCEPTION (500)*\n"
            f"Path: `{method} {path}`\n"
            f"Correlation ID: `{corr_id}`\n\n"
            f"*Error Trace:*\n`{error_msg[:300]}`"
        )
        await telegram_bot.send_interactive_card(
            title="SYSTEM EXCEPTION ALERT",
            summary=alert_summary,
            entity_type="SYSTEM_ERROR",
            entity_id=corr_id,
        )
    except Exception as telegram_exc:
        logger.warning("Could not dispatch Telegram error alert", error=str(telegram_exc))

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error_code": "INTERNAL_SERVER_ERROR",
            "message": "An internal server error occurred. The incident has been logged and dispatched to Telegram Command Center.",
            "correlation_id": corr_id,
        },
    )
