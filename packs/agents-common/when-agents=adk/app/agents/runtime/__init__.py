"""Agent runtime adapter: the only package that imports the agent framework (Google ADK).

An agent is a `Spec`: a name, a model alias, its instruction (loaded from its prompt file), its
output model and its tools. `run(spec, text)` runs it once and returns a `Result`: the reply as the
output model, or a finding. The output model is ADK's `output_schema`, so a provider that enforces
structured output does (tools still run first). A reply that doesn't fit gets one retry that says
what was wrong; a second miss is a finding, never a crash or a guess
(docs/guidelines/agent-engineering.md §4).

ADK's model calls go through the model facade by alias, so they're logged as every call is and
evals replay them. ADK still gets the alias's real model string, which it reads for each
provider's quirks.
"""

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import Any

from google.adk.agents import LlmAgent
from google.adk.models.lite_llm import LiteLlm, LiteLLMClient
from google.adk.runners import InMemoryRunner
from google.genai import types
from pydantic import BaseModel, ValidationError

from app.facades import llm
from app.facades.logging import get_logger

_log = get_logger("agents.runtime")


@dataclass(frozen=True)
class Spec[T: BaseModel]:
    name: str
    alias: str
    instruction: str
    output: type[T]
    tools: Sequence[Callable[..., Any]] = ()


@dataclass(frozen=True)
class Result[T: BaseModel]:
    output: T | None = None
    finding: str | None = None  # why there's no output


class _ViaFacade(LiteLLMClient):
    """ADK's LiteLLM client, sending every call through the facade by alias."""

    def __init__(self, alias: str) -> None:
        self._alias = alias

    async def acompletion(
        self, model: Any, messages: Any, tools: Any, **kwargs: Any
    ) -> Any:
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


def _json(text: str) -> str:
    """The reply without a Markdown code fence, which some models add around JSON."""
    text = text.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[-1].removesuffix("```")
    return text


async def run[T: BaseModel](spec: Spec[T], text: str) -> Result[T]:
    runner = InMemoryRunner(agent=_agent(spec), app_name=spec.name)
    session = await runner.session_service.create_session(
        app_name=spec.name, user_id="runtime"
    )
    message, error = text, ""
    for _ in range(2):  # the reply, then one retry
        reply = ""
        async for event in runner.run_async(
            user_id="runtime",
            session_id=session.id,
            new_message=types.Content(role="user", parts=[types.Part(text=message)]),
        ):
            if event.is_final_response() and event.content and event.content.parts:
                reply = "".join(part.text or "" for part in event.content.parts)
        try:
            return Result(output=spec.output.model_validate_json(_json(reply)))
        except ValidationError as exc:
            error = "; ".join(
                f"{'.'.join(map(str, e['loc'])) or 'reply'}: {e['msg']}"
                for e in exc.errors()
            )
            message = f"That reply didn't fit the schema ({error}). Reply again with the JSON only."
    _log.warning("agents.finding", agent=spec.name, reason="output_unfit", error=error)
    return Result(
        finding=f"The reply didn't fit {spec.output.__name__} after one retry: {error}"
    )
