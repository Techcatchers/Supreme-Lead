"""Tracing: a span for each agent run, model call and tool call, the same on every framework, with
no prompt, reply or tool text unless it's switched on."""

import json
from typing import Any

import pytest
from opentelemetry.sdk.trace import ReadableSpan
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

from app.agents import runtime
from app.facades import llm, tracing
from tests.test_runtime import SPEC, Label, clock, replies, tool_call

SECRET = "What is the secret plan?"


def attributes(span: ReadableSpan) -> dict[str, Any]:
    return dict(span.attributes or {})


def text(spans: InMemorySpanExporter) -> str:
    """Every attribute of every span, as one string to search."""
    return json.dumps([attributes(s) for s in spans.get_finished_spans()], default=str)


def root(spans: InMemorySpanExporter) -> ReadableSpan:
    (found,) = [s for s in spans.get_finished_spans() if s.parent is None]
    return found


def trace_of(span: ReadableSpan) -> int:
    assert span.context
    return span.context.trace_id


def model_calls(spans: InMemorySpanExporter) -> list[ReadableSpan]:
    """The facade's model calls: its own `chat` spans, or the framework's that it adds to."""
    return [s for s in spans.get_finished_spans() if "app.llm.alias" in attributes(s)]


@pytest.mark.anyio
async def test_a_model_call_is_a_span_with_tokens_and_no_text(
    spans: InMemorySpanExporter,
) -> None:
    await llm.complete(
        "fast", [{"role": "user", "content": SECRET}], mock_response="Nothing."
    )
    (call,) = model_calls(spans)
    got = attributes(call)
    assert call.name == "chat anthropic/claude-test"
    assert got["openinference.span.kind"] == "LLM"
    assert got["gen_ai.provider.name"] == "anthropic"
    assert got["app.llm.alias"] == "fast"
    assert got["llm.token_count.total"] == (
        got["gen_ai.usage.input_tokens"] + got["gen_ai.usage.output_tokens"]
    )
    assert SECRET not in text(spans)
    assert "Nothing." not in text(spans)


@pytest.mark.anyio
async def test_with_content_on_a_span_holds_the_prompt_and_the_reply(
    spans: InMemorySpanExporter, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv(tracing.CONTENT, "true")
    await llm.complete(
        "fast", [{"role": "user", "content": SECRET}], mock_response="Nothing."
    )
    (call,) = model_calls(spans)
    assert SECRET in attributes(call)["input.value"]
    assert "Nothing." in attributes(call)["output.value"]


@pytest.mark.anyio
async def test_an_agent_run_is_one_trace_around_its_model_calls(
    spans: InMemorySpanExporter, monkeypatch: pytest.MonkeyPatch
) -> None:
    replies(monkeypatch, '{"label": "yes"}', '{"is_question": true}')  # one retry
    await runtime.run(SPEC, SECRET)
    run = root(spans)
    assert run.name == "invoke_agent labeller"
    assert attributes(run)["openinference.span.kind"] == "AGENT"
    assert attributes(run)["app.agent.outcome"] == "output"
    calls = model_calls(spans)
    assert len(calls) == 2
    assert {trace_of(c) for c in calls} == {trace_of(run)}
    assert all(attributes(c)["openinference.span.kind"] == "LLM" for c in calls)
    assert SECRET not in text(spans)


@pytest.mark.anyio
async def test_a_finding_is_on_the_run_span(
    spans: InMemorySpanExporter, monkeypatch: pytest.MonkeyPatch
) -> None:
    replies(monkeypatch, "not json", "still not json")
    result = await runtime.run(SPEC, "x")
    assert attributes(root(spans))["app.agent.outcome"] == "finding"
    assert attributes(root(spans))["app.agent.finding"] == result.finding


@pytest.mark.anyio
async def test_a_tool_call_is_a_span_in_the_run(
    spans: InMemorySpanExporter, monkeypatch: pytest.MonkeyPatch
) -> None:
    spec = runtime.Spec(
        name="clock",
        alias="fast",
        instruction="Tell the time.",
        output=Label,
        tools=[clock],
    )
    replies(monkeypatch, tool_call("clock", city="Oslo"), '{"is_question": false}')
    await runtime.run(spec, "Time in Oslo.")
    (tool,) = [s for s in spans.get_finished_spans() if s.name == "execute_tool clock"]
    assert attributes(tool)["openinference.span.kind"] == "TOOL"
    assert trace_of(tool) == trace_of(root(spans))
    assert "Oslo" not in text(spans)


def test_with_no_endpoint_tracing_is_off() -> None:
    assert tracing.provider() is None


def test_an_endpoint_sends_spans_to_it(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://localhost:6006")
    monkeypatch.setenv("OTEL_SERVICE_NAME", "traced")
    made = tracing.provider()
    assert made is not None
    assert made.resource.attributes["service.name"] == "traced"
    made.shutdown()
