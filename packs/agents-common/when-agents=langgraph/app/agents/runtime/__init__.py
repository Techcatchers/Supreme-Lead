"""Agent runtime adapter: the only package that imports the agent framework (LangGraph).

`run(spec, text)` runs an agent `Spec` as a small graph. `answer` calls the model facade by the
spec's alias; `act` runs the tool calls it asks for and loops back; `check` reads the reply into the
output model, or sends one retry that says what was wrong. A second miss, or a tool loop past
`CALLS` model calls, is a finding, never a crash or a guess
(docs/guidelines/agent-engineering.md §4).

Nodes call the facade, never LangChain's chat models, so every call is logged and evals replay it.
"""

import inspect
import json
from typing import Any, TypedDict

from langchain_core.utils.function_calling import convert_to_openai_tool
from langgraph.constants import END, START

# langgraph is one namespace across three distributions, so Pyright finds no stubs for it.
from langgraph.graph.state import StateGraph  # pyright: ignore[reportMissingTypeStubs]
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


class _State(TypedDict):
    messages: list[dict[str, Any]]
    tries: int
    calls: int
    output: Any
    error: str


def _graph(spec: Spec[Any]) -> Any:
    tools = {fn.__name__: fn for fn in spec.tools}
    schemas = [convert_to_openai_tool(fn) for fn in spec.tools] or None

    async def answer(state: _State) -> dict[str, Any]:
        if state["calls"] >= CALLS:
            raise CallLimitError
        # With tools the structure comes from `check` and its retry: forcing it on every turn
        # stops some providers from calling tools at all.
        response = await llm.acompletion(
            spec.alias,
            messages=state["messages"],
            tools=schemas,
            response_format=None if schemas else spec.output,
        )
        reply = response.choices[0].message.model_dump(exclude_none=True)
        return {"messages": [*state["messages"], reply], "calls": state["calls"] + 1}

    async def act(state: _State) -> dict[str, Any]:
        results: list[dict[str, Any]] = []
        for call in state["messages"][-1]["tool_calls"]:
            value = tools[call["function"]["name"]](
                **json.loads(call["function"]["arguments"] or "{}")
            )
            if inspect.isawaitable(value):
                value = await value
            results.append(
                {
                    "role": "tool",
                    "tool_call_id": call["id"],
                    "content": json.dumps(value, default=str),
                }
            )
        return {"messages": [*state["messages"], *results]}

    def check(state: _State) -> dict[str, Any]:
        result = parse(spec.output, state["messages"][-1].get("content") or "")
        if not isinstance(result, str):
            return {"output": result}
        return {
            "tries": state["tries"] + 1,
            "error": result,
            "messages": [
                *state["messages"],
                {"role": "user", "content": retry(result)},
            ],
        }

    def after_answer(state: _State) -> str:
        return "act" if state["messages"][-1].get("tool_calls") else "check"

    def after_check(state: _State) -> str:
        done = state["output"] is not None or state["tries"] >= TRIES
        return END if done else "answer"

    graph: Any = StateGraph(_State)  # LangGraph's own types are partial
    graph.add_node("answer", answer)
    graph.add_node("act", act)
    graph.add_node("check", check)
    graph.add_edge(START, "answer")
    graph.add_conditional_edges("answer", after_answer)
    graph.add_edge("act", "answer")
    graph.add_conditional_edges("check", after_check)
    return graph.compile()


def _instruction(spec: Spec[Any]) -> str:
    if not spec.tools:  # the schema goes as response_format, which providers enforce
        return spec.instruction
    schema = json.dumps(spec.output.model_json_schema())
    return (
        f"{spec.instruction}\n\nWhen you have the answer, reply with one JSON object and "
        f"nothing else: an instance of this JSON Schema, not the schema itself: {schema}"
    )


async def run[T: BaseModel](spec: Spec[T], text: str) -> Result[T]:
    state: _State = {
        "messages": [
            {"role": "system", "content": _instruction(spec)},
            {"role": "user", "content": text},
        ],
        "tries": 0,
        "calls": 0,
        "output": None,
        "error": "",
    }
    try:  # CALLS model calls are 2 * CALLS steps, inside LangGraph's default limit of 25
        final = await _graph(spec).ainvoke(state)
    except CallLimitError:
        return over_limit(spec)
    if final["output"] is not None:
        return Result(output=final["output"])
    return unfit(spec, final["error"])
