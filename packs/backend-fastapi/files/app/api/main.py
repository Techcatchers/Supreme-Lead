"""FastAPI app factory with a lifespan (no deprecated startup/shutdown events)."""

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI

@@IF agents@@
from app.facades import llm, tracing
@@ENDIF@@
from app.facades.logging import configure_logging, get_logger


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncGenerator[None]:
    """Start and stop shared resources (pools, clients) here."""
    configure_logging()
@@IF agents@@
    tracing.configure()  # spans to OTEL_EXPORTER_OTLP_ENDPOINT; unset, tracing is off
    llm.check()  # an unset MODEL_ variable or a missing provider key stops the app here
@@ENDIF@@
    get_logger("api").info("app.started")
    yield
@@IF agents@@
    tracing.shutdown()  # sends the spans still queued
@@ENDIF@@


def create_app() -> FastAPI:
    """Build the FastAPI application."""
    application = FastAPI(
        title="@@PROJECT_NAME@@",
        lifespan=lifespan,
    )

    @application.get("/api/health")
    async def health() -> dict[str, str]:
        # The service's name: another project's API on the same port also answers 200.
        return {"status": "ok", "service": "@@PROJECT_SLUG@@"}

    return application


app = create_app()
