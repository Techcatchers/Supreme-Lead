"""Tracing facade: the only module that imports OpenTelemetry.

Every agent run, model call and tool call is a span, named and labelled by OpenTelemetry's GenAI
conventions (`invoke_agent`, `chat`, `execute_tool`; `gen_ai.*`), with OpenInference's kinds and
token counts beside them, which Phoenix reads. Spans go to any OTLP backend, set by
OpenTelemetry's own variables (`OTEL_*`) in `.env` or the environment:

- `OTEL_EXPORTER_OTLP_ENDPOINT`: where traces go. Unset, tracing is off. `make up` runs Phoenix
  and points the api at it; read them at http://localhost:6006.
- `OTEL_EXPORTER_OTLP_HEADERS`: a backend's key, such as Langfuse's `Authorization=Basic%20...`.
- `OTEL_SERVICE_NAME`: the service's name in traces; the project's by default.

A span holds names, models, tokens, cost and timings, never prompt, reply or tool text, unless
`OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT=true`: that's for debugging on your own
machine, never for production, where traces leave the app. An error's message can quote any of
them, so a failed span keeps only the error's type.
"""

import json
import os
from collections.abc import Generator, Sequence
from contextlib import contextmanager
from pathlib import Path
from typing import Any, overload

from dotenv import dotenv_values
from opentelemetry import context, trace
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import SERVICE_NAME, Resource
from opentelemetry.sdk.trace import Event, ReadableSpan, SpanProcessor, TracerProvider
from opentelemetry.sdk.trace import Span as SdkSpan
from opentelemetry.sdk.trace.export import (
    BatchSpanProcessor,
    SimpleSpanProcessor,
    SpanExporter,
    SpanExportResult,
)
from opentelemetry.trace import Status

from app.facades.logging import get_logger

ROOT = Path(__file__).resolve().parents[2]
DOTENV = ROOT / ".env"
SERVICE = "@@PROJECT_SLUG@@"
CONTENT = "OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT"
_CONTENT_ON = frozenset({"1", "true", "span_only", "span_and_event"})
_ERROR_TYPE = "exception.type"
# OpenInference's span kind for each GenAI operation, by the span name's first word, so a
# framework's own spans (ADK's) get a kind too.
_KINDS = {
    "invoke_agent": "AGENT",
    "invoke_workflow": "CHAIN",
    "chat": "LLM",
    "generate_content": "LLM",
    "execute_tool": "TOOL",
}
type Value = str | bool | int | float
_tracer = trace.get_tracer("app")
_providers: list[TracerProvider] = []  # the one `configure()` set, for `shutdown()`
_log = get_logger("tracing")


class _Kinds(SpanProcessor):
    """Gives each GenAI span OpenInference's kind as it starts."""

    def on_start(
        self, span: SdkSpan, parent_context: context.Context | None = None
    ) -> None:
        kind = _KINDS.get(span.name.split(" ", 1)[0])
        if kind and not (span.attributes or {}).get("openinference.span.kind"):
            span.set_attribute("openinference.span.kind", kind)

    def on_end(self, span: ReadableSpan) -> None:
        """Nothing to do: the kind is set as the span starts."""


def content() -> bool:
    """Whether spans may hold prompt, reply and tool text (the GenAI conventions' own switch)."""
    return os.environ.get(CONTENT, "").strip().lower() in _CONTENT_ON


def _without_error_text(span: ReadableSpan) -> ReadableSpan:
    """The span as it was, with a failure's type but not its message or stack trace."""
    return ReadableSpan(
        name=span.name,
        context=span.context,
        parent=span.parent,
        resource=span.resource,
        attributes=span.attributes,
        events=[
            Event(
                event.name,
                {k: v for k, v in (event.attributes or {}).items() if k == _ERROR_TYPE},
                event.timestamp,
            )
            if event.name == "exception"
            else event
            for event in span.events
        ],
        links=span.links,
        kind=span.kind,
        status=Status(span.status.status_code),  # its description is the message
        start_time=span.start_time,
        end_time=span.end_time,
        instrumentation_scope=span.instrumentation_scope,
    )


class _NoErrorText(SpanExporter):
    """Stands before the exporter, so no span leaves with an error's text unless `content()`
    allows it: ours, or one the framework opened (ADK's)."""

    def __init__(self, exporter: SpanExporter) -> None:
        self._exporter = exporter

    def export(self, spans: Sequence[ReadableSpan]) -> SpanExportResult:
        if not content():
            spans = [_without_error_text(span) for span in spans]
        return self._exporter.export(spans)

    def shutdown(self) -> None:
        self._exporter.shutdown()

    def force_flush(self, timeout_millis: int = 30000) -> bool:
        return self._exporter.force_flush(timeout_millis)


@overload
def provider(exporter: None = None) -> TracerProvider | None: ...
@overload
def provider(exporter: SpanExporter) -> TracerProvider: ...
def provider(exporter: SpanExporter | None = None) -> TracerProvider | None:
    """The tracer provider the environment asks for: OTLP in batches, or None with no endpoint.
    Tests pass their own exporter, which gets every span as it ends, and `.env` isn't read."""
    if exporter is None:  # .env's OTEL_ settings fill what the environment doesn't set
        for key, value in dotenv_values(DOTENV).items():
            if key.startswith("OTEL_") and value is not None:
                os.environ.setdefault(key, value)
    endpoint = os.environ.get("OTEL_EXPORTER_OTLP_TRACES_ENDPOINT") or os.environ.get(
        "OTEL_EXPORTER_OTLP_ENDPOINT"
    )
    if exporter is None and not endpoint:
        return None
    name = os.environ.get("OTEL_SERVICE_NAME") or SERVICE
    # Phoenix files traces by project, named by this resource attribute: the service's name.
    resource = Resource.create({SERVICE_NAME: name, "openinference.project.name": name})
    made = TracerProvider(resource=resource)
    made.add_span_processor(_Kinds())
    made.add_span_processor(
        SimpleSpanProcessor(_NoErrorText(exporter))
        if exporter
        else BatchSpanProcessor(_NoErrorText(OTLPSpanExporter()))
    )
    return made


def configure() -> None:
    """At startup: send spans where the environment says, or log that tracing is off."""
    made = provider()
    if made is None:
        _log.info("tracing.off", why="OTEL_EXPORTER_OTLP_ENDPOINT is unset")
        return
    trace.set_tracer_provider(made)
    _providers.append(made)
    _log.info("tracing.on", content=content())


def shutdown() -> None:
    """At shutdown: send the spans still queued."""
    while _providers:
        _providers.pop().shutdown()


def _text(value: Any) -> tuple[str, str]:
    if isinstance(value, str):
        return value, "text/plain"
    return json.dumps(value, default=str), "application/json"


class Span:
    """A span the caller adds results to. Text goes on only when `content()` allows it."""

    def __init__(
        self, span: trace.Span, attributes: dict[str, Value | None], given: Any
    ) -> None:
        self._span = span
        self._set(attributes)
        self._io("input", given)

    def _set(self, attributes: dict[str, Value | None]) -> None:
        if self._span.is_recording():
            self._span.set_attributes(
                {key: value for key, value in attributes.items() if value is not None}
            )

    def _io(self, which: str, value: Any) -> None:
        if content() and self._span.is_recording():
            text, mime = _text(value)
            self._set({f"{which}.value": text, f"{which}.mime_type": mime})

    def output(self, value: Any) -> None:
        """What came back: a reply, a tool's result, or an agent's output or finding (text: see
        `content`)."""
        self._io("output", value)

    def usage(
        self,
        *,
        model: str | None,
        tokens_in: int,
        tokens_out: int,
        cost_usd: float | None,
        fallback: bool = False,
    ) -> None:
        """A model call's tokens and cost, by the GenAI conventions and OpenInference's, and
        whether the alias's fallback answered."""
        self._set(
            {
                "app.llm.fallback": fallback,
                "gen_ai.response.model": model,
                "gen_ai.usage.input_tokens": tokens_in,
                "gen_ai.usage.output_tokens": tokens_out,
                "llm.token_count.prompt": tokens_in,
                "llm.token_count.completion": tokens_out,
                "llm.token_count.total": tokens_in + tokens_out,
                "llm.cost.total": cost_usd,
            }
        )

    def result(self, *, finding: str | None, grounding: float | None) -> None:
        """An agent run's outcome: an output, or a finding by its kind (`Result.reason`). Why goes
        to `output`: it can quote the reply."""
        self._set(
            {
                "app.agent.outcome": "finding" if finding else "output",
                "app.agent.finding": finding,
                "app.agent.grounding": grounding,
            }
        )


@contextmanager
def _span(
    name: str, attributes: dict[str, Value | None], given: Any
) -> Generator[Span]:
    # start_as_current_span records an exception that escapes, and marks the span an error;
    # `_NoErrorText` keeps its message from leaving.
    with _tracer.start_as_current_span(name) as raw:
        yield Span(raw, attributes, given)


@contextmanager
def agent(name: str, text: str) -> Generator[Span]:
    """An agent run, retries and fact-check included: `invoke_agent <name>`."""
    with _span(
        f"invoke_agent {name}",
        {"gen_ai.operation.name": "invoke_agent", "gen_ai.agent.name": name},
        text,
    ) as span:
        yield span


@contextmanager
def model_call(
    alias: str, model: str, messages: Any, *, own: bool = True
) -> Generator[Span]:
    """A model call: `chat <model>`. With `own=False` the framework has already opened the call's
    span (ADK's `generate_content`), and these go on it, so the call isn't counted twice."""
    attributes: dict[str, Value | None] = {
        "gen_ai.request.model": model,
        "gen_ai.provider.name": model.split("/", 1)[0] if "/" in model else None,
        "llm.model_name": model,
        "app.llm.alias": alias,
    }
    if not own:
        yield Span(trace.get_current_span(), attributes, messages)
        return
    attributes["gen_ai.operation.name"] = "chat"
    with _span(f"chat {model}", attributes, messages) as span:
        yield span


@contextmanager
def tool(name: str, arguments: Any) -> Generator[Span]:
    """A tool call: `execute_tool <name>`."""
    attributes: dict[str, Value | None] = {
        "gen_ai.operation.name": "execute_tool",
        "gen_ai.tool.name": name,
        "tool.name": name,
    }
    with _span(f"execute_tool {name}", attributes, arguments) as span:
        yield span
