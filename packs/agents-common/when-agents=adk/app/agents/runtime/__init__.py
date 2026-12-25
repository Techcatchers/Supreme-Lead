"""Agent runtime adapter: the only package that imports the agent framework (Google ADK).

An agent is a `Spec`: a name, a model alias, its instruction (loaded from its prompt file), its
output model and its tools. `run(spec, text)` runs it once and returns a `Result`: the reply as the
output model, or a finding. The output model is ADK's `output_schema`, so a provider that enforces
structured output does (tools still run first). A reply that doesn't fit gets one retry that says
what was wrong; a second miss, or a tool loop past `CALLS` model calls, is a finding, never a
crash or a guess
(docs/guidelines/agent-engineering.md §4).

`run(spec, text, facts=...)` also fact-checks the reply against those facts with ADK's
`GroundingPlugin`. Its backend is our judge (`grounding.py`), so the check works on any model and
evals replay it. A reply its facts state less than `GROUNDED` of gets one retry, then is a finding;
a check that fails is a finding too, never a pass.

ADK's model calls go through the model facade by alias, so they're logged as every call is and
evals replay them. ADK still gets the alias's real model string, which it reads for each
provider's quirks.

Each run is an `invoke_agent` span (`app/facades/tracing.py`) around ADK's own: its runs, model
calls (with the facade's alias, tokens and cost added) and tool calls. ADK puts prompt and reply
text on its spans only when the tracing facade allows it.
"""

from collections.abc import Callable, Sequence
from functools import partial
from typing import Any

from google.adk.agents import LlmAgent, RunConfig
from google.adk.apps import App
from google.adk.integrations.discovery_engine import (
    Fact,
    FactChunk,
    GroundingLimits,
    GroundingPlugin,
    GroundingResult,
    GroundingStatus,
)
from google.adk.models.lite_llm import LiteLlm, LiteLLMClient
from google.adk.plugins.base_plugin import BasePlugin
from google.adk.runners import InMemoryRunner
from google.adk.telemetry import ContentCapturingMode, TelemetryConfig
from google.genai import types
from pydantic import BaseModel

from app.agents.runtime import grounding
from app.agents.runtime.grounding import GROUNDED
from app.agents.runtime.spec import (
    CALLS,
    TRIES,
    CallLimitError,
    Result,
    Spec,
    over_limit,
    parse,
    reground,
    retry,
    unchecked,
    unfit,
    ungrounded,
)
from app.facades import llm, tracing

__all__ = ["CALLS", "GROUNDED", "Result", "Spec", "run"]


class _ViaFacade(LiteLLMClient):
    """ADK's LiteLLM client, sending every call through the facade by alias, and counting them."""

    def __init__(self, alias: str) -> None:
        self._alias = alias
        self._calls = 0

    async def acompletion(
        self, model: Any, messages: Any, tools: Any, **kwargs: Any
    ) -> Any:
        if self._calls >= CALLS:
            raise CallLimitError
        self._calls += 1
        return await llm.acompletion(  # its span is ADK's generate_content
            self._alias, own_span=False, messages=messages, tools=tools, **kwargs
        )


class _Judge:
    """`GroundingPlugin`'s backend: our judge on the facade, so the check runs on any model and is
    replayed. On Google Cloud, ADK's own backend is Vertex AI's Check Grounding API:
    `GroundingPlugin(client=CheckGroundingClient())` with `google-adk[gcp]` (evals don't replay it).
    """

    limits = GroundingLimits()

    async def check_grounding_async(
        self, *, answer_candidate: str, facts: Sequence[FactChunk]
    ) -> GroundingResult:
        found = await grounding.check(answer_candidate, [fact.text for fact in facts])
        return GroundingResult(
            status=GroundingStatus.OK,
            num_facts_evaluated=len(facts),
            metadata=_citations(answer_candidate, found, facts),
            support_score=found.score,
            num_claims=len(found.sentences),
        )

    async def close(self) -> None:
        """Nothing to release: the model facade holds the connections."""


def _citations(
    answer: str, found: grounding.Grounding, facts: Sequence[FactChunk]
) -> types.GroundingMetadata:
    """The claims as ADK's citations: each one's place in the answer and the facts that state it."""
    text = answer.encode()
    supports: list[types.GroundingSupport] = []
    for claim in found.sentences:
        if not claim.sources:
            continue
        start = text.find(claim.text.encode())
        supports.append(
            types.GroundingSupport(
                segment=types.Segment(
                    start_index=start if start >= 0 else None,
                    end_index=start + len(claim.text.encode()) if start >= 0 else None,
                    text=claim.text,
                ),
                grounding_chunk_indices=[n - 1 for n in claim.sources],
            )
        )
    return types.GroundingMetadata(
        grounding_chunks=[
            types.GroundingChunk(
                retrieved_context=types.GroundingChunkRetrievedContext(text=fact.text)
            )
            for fact in facts
        ],
        grounding_supports=supports or None,
    )


def _agent(spec: Spec[Any]) -> LlmAgent:
    return LlmAgent(
        name=spec.name,
        model=LiteLlm(model=llm.model(spec.alias), llm_client=_ViaFacade(spec.alias)),
        instruction=spec.instruction,
        output_schema=spec.output,  # structured output where the provider enforces it
        tools=list(spec.tools),
    )


def _telemetry() -> RunConfig:
    """ADK's spans carry text when the tracing facade allows it, never by ADK's own default."""
    mode = (
        ContentCapturingMode.SPAN_ONLY
        if tracing.content()
        else ContentCapturingMode.NO_CONTENT
    )
    return RunConfig(telemetry=TelemetryConfig(capture_message_content=mode))


async def _reply(runner: InMemoryRunner, session_id: str, message: str) -> str:
    reply = ""
    async for event in runner.run_async(
        user_id="runtime",
        session_id=session_id,
        new_message=types.Content(role="user", parts=[types.Part(text=message)]),
        run_config=_telemetry(),
    ):
        if event.is_final_response() and event.content and event.content.parts:
            reply = "".join(part.text or "" for part in event.content.parts)
    return reply


async def run[T: BaseModel](
    spec: Spec[T], text: str, facts: Sequence[str] = ()
) -> Result[T]:
    with tracing.agent(spec.name, text) as span:
        result = await _run(spec, text, facts)
        span.result(finding=result.reason, grounding=result.grounding)
        span.output(result.output.model_dump() if result.output else result.finding)
        return result


async def _run[T: BaseModel](
    spec: Spec[T], text: str, facts: Sequence[str]
) -> Result[T]:
    checks: list[GroundingResult] = []

    def keep(*, grounding_result: GroundingResult, **_: Any) -> None:
        checks.append(grounding_result)

    plugins: list[BasePlugin] = []
    if facts:
        plugins.append(
            GroundingPlugin(
                client=_Judge(),
                facts=[Fact(text=fact) for fact in facts],
                on_result=keep,
                agent_names={spec.name},
            )
        )
    runner = InMemoryRunner(
        app=App(name=spec.name, root_agent=_agent(spec), plugins=plugins)
    )
    session = await runner.session_service.create_session(
        app_name=spec.name, user_id="runtime"
    )
    message = text
    miss: Callable[[], Result[Any]] = partial(unfit, spec, "no reply")
    for _ in range(TRIES):
        checks.clear()
        try:
            reply = await _reply(runner, session.id, message)
        except CallLimitError:
            return over_limit(spec)
        result = parse(spec.output, reply)
        if isinstance(result, str):
            miss, message = partial(unfit, spec, result), retry(result)
            continue
        if not facts:
            return Result(output=result)
        check = checks[-1] if checks else None
        if check is None or check.support_score is None:
            return unchecked(
                spec, (check.error or check.status) if check else "none ran"
            )
        if check.support_score >= GROUNDED:
            return Result(output=result, grounding=check.support_score)
        score = check.support_score
        miss, message = partial(ungrounded, spec, score), reground(score)
    return miss()
