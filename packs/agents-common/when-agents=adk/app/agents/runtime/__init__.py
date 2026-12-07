"""Agent runtime adapter: the only package that imports the agent framework (Google ADK).

An agent is a `Spec`: a name, a model alias, its instruction (loaded from its prompt file), its
output model and its tools. `run(spec, text)` runs it once and returns a `Result`: the reply as the
output model, or a finding. The output model is ADK's `output_schema`, so a provider that enforces
structured output does (tools still run first). A reply that doesn't fit gets one retry that says
what was wrong; a second miss, or a tool loop past `CALLS` model calls, is a finding, never a
crash or a guess
(docs/guidelines/agent-engineering.md §4).

ADK's model calls go through the model facade by alias, so they're logged as every call is and
evals replay them. ADK still gets the alias's real model string, which it reads for each
provider's quirks.
"""

from typing import Any

from google.adk.agents import LlmAgent
from google.adk.models.lite_llm import LiteLlm, LiteLLMClient
from google.adk.runners import InMemoryRunner
from google.genai import types
from pydantic import BaseModel

from app.agents.runtime.spec import (
    CALLS,
    TRIES,
    CallLimitError,
    Result,
    Spec,
    over_limit,
    parse,
    retry,
    unfit,
)
from app.facades import llm

__all__ = ["CALLS", "Result", "Spec", "run"]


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
        return await llm.acompletion(
            self._alias, messages=messages, tools=tools, **kwargs
        )


def _agent(spec: Spec[Any]) -> LlmAgent:
    return LlmAgent(
        name=spec.name,
        model=LiteLlm(model=llm.model(spec.alias), llm_client=_ViaFacade(spec.alias)),
        instruction=spec.instruction,
        output_schema=spec.output,  # structured output where the provider enforces it
        tools=list(spec.tools),
    )


async def run[T: BaseModel](spec: Spec[T], text: str) -> Result[T]:
    runner = InMemoryRunner(agent=_agent(spec), app_name=spec.name)
    session = await runner.session_service.create_session(
        app_name=spec.name, user_id="runtime"
    )
    message, error = text, ""
    for _ in range(TRIES):
        reply = ""
        try:
            async for event in runner.run_async(
                user_id="runtime",
                session_id=session.id,
                new_message=types.Content(
                    role="user", parts=[types.Part(text=message)]
                ),
            ):
                if event.is_final_response() and event.content and event.content.parts:
                    reply = "".join(part.text or "" for part in event.content.parts)
        except CallLimitError:
            return over_limit(spec)
        result = parse(spec.output, reply)
        if not isinstance(result, str):
            return Result(output=result)
        error, message = result, retry(result)
    return unfit(spec, error)
