"""Logging facade (docs/guidelines/logging-and-debugging.md): structured logs via structlog."""

import logging
from typing import cast

import structlog
from structlog.typing import FilteringBoundLogger

from app.settings import get_settings


def configure_logging() -> None:
    """Configure structured logging once at startup (JSON in the cloud, console locally)."""
    settings = get_settings()
    renderer = (
        structlog.processors.JSONRenderer()
        if settings.log_format == "json"
        else structlog.dev.ConsoleRenderer()
    )
    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso", utc=True),
            renderer,
        ],
        wrapper_class=structlog.make_filtering_bound_logger(
            logging.getLevelNamesMapping()[settings.log_level]
        ),
    )


def get_logger(name: str) -> FilteringBoundLogger:
    """Return a structured logger bound to ``name``. The only way code should log."""
    return cast("FilteringBoundLogger", structlog.get_logger(name))
