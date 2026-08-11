"""Centralized structured JSON logging configuration using structlog."""

import logging
import sys
from typing import Any
import structlog
from app.core.config import settings
from app.observability.context import get_request_context


def add_request_context(
    logger: Any, method_name: str, event_dict: dict[str, Any]
) -> dict[str, Any]:
    """Injects current request_id and agent_run_id into all log events."""
    ctx = get_request_context()
    if ctx.get("request_id"):
        event_dict["request_id"] = ctx["request_id"]
    if ctx.get("agent_run_id"):
        event_dict["agent_run_id"] = ctx["agent_run_id"]
    return event_dict


def mask_sensitive_data(
    logger: Any, method_name: str, event_dict: dict[str, Any]
) -> dict[str, Any]:
    """Sanitizes sensitive information such as API keys from log dictionaries."""
    dummy_key = settings.GROQ_API_KEY
    for k, v in list(event_dict.items()):
        if isinstance(v, str) and (dummy_key in v or "gsk_" in v):
            event_dict[k] = "[REDACTED_API_KEY]"
    return event_dict


def setup_logging() -> None:
    """Configures structlog to emit JSON structured log entries to stdout."""
    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO),
    )

    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            add_request_context,
            mask_sensitive_data,
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.JSONRenderer(),
        ],
        wrapper_class=structlog.make_filtering_bound_logger(
            getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO)
        ),
        context_class=dict,
        logger_factory=structlog.PrintLoggerFactory(),
        cache_logger_on_first_use=True,
    )


def get_logger(component: str = "app") -> Any:
    """Returns a bound structlog logger for a specific component."""
    return structlog.get_logger().bind(component=component)


# Initialize logging configuration on module import
setup_logging()
logger = get_logger("observability")
