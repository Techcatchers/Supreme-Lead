from collections.abc import Iterator
from pathlib import Path

import pytest
from opentelemetry import trace
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

from app.facades import llm, tracing

_SPANS = InMemorySpanExporter()


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


@pytest.fixture(scope="session", autouse=True)
def tracer() -> None:
    """Spans go to memory. OpenTelemetry sets its tracer provider once per process, so here."""
    trace.set_tracer_provider(tracing.provider(_SPANS))


@pytest.fixture
def spans() -> InMemorySpanExporter:
    """The spans this test made."""
    _SPANS.clear()
    return _SPANS


@pytest.fixture(autouse=True)
def models(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Iterator[None]:
    """Every test sees the same models and a stand-in key, never the developer's .env. Calls in
    tests pass `mock_response`, so no model is ever reached. Tracing is off and holds no text, as
    with nothing set."""
    monkeypatch.setattr(llm, "DOTENV", tmp_path / "no.env")
    monkeypatch.setattr(tracing, "DOTENV", tmp_path / "no.env")
    for alias in ("WORKHORSE", "EVERYDAY", "FAST"):
        monkeypatch.setenv(f"MODEL_{alias}", "anthropic/claude-test")
        for suffix in ("_API_BASE", "_FALLBACK", "_FALLBACK_API_BASE"):
            monkeypatch.delenv(f"MODEL_{alias}{suffix}", raising=False)
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    for name in (
        "OTEL_EXPORTER_OTLP_ENDPOINT",
        "OTEL_EXPORTER_OTLP_TRACES_ENDPOINT",
        tracing.CONTENT,
    ):
        monkeypatch.delenv(name, raising=False)
    llm._config.cache_clear()
    yield
    llm._config.cache_clear()
