"""The runtime adapter's contract, the same for every framework: these tests pass unchanged on ADK
and on LangGraph."""

import json
from typing import Any

import pytest
from pydantic import BaseModel
from structlog.testing import capture_logs

from app.agents import runtime
from app.agents.runtime import grounding
from app.facades import llm


class Label(BaseModel):
    is_question: bool


class Time(BaseModel):
    time: str


SPEC = runtime.Spec(
    name="labeller", alias="fast", instruction="Is the text a question?", output=Label
)


def clock(city: str) -> str:
    """The local time in a city."""
    return f"09:00 in {city}"


async def weather(city: str) -> str:
    """The weather in a city."""
    return f"rain in {city}"


def replies(monkeypatch: pytest.MonkeyPatch, *answers: Any) -> list[Any]:
    """The facade answers with these replies in turn, through LiteLLM's mock path."""
    real, queue, sent = llm.acompletion, list(answers), []

    async def fake(alias: str, **params: Any) -> Any:
        sent.append(params["messages"])
        return await real(alias, mock_response=queue.pop(0), **params)

    monkeypatch.setattr(llm, "acompletion", fake)
    return sent


def tool_call(name: str, **arguments: Any) -> dict[str, Any]:
    call = {
        "id": "call-1",
        "type": "function",
        "function": {"name": name, "arguments": json.dumps(arguments)},
    }
    message = {"role": "assistant", "content": None, "tool_calls": [call]}
    return {
        "choices": [{"index": 0, "finish_reason": "tool_calls", "message": message}]
    }


@pytest.mark.anyio
async def test_a_reply_that_fits_is_the_output(monkeypatch: pytest.MonkeyPatch) -> None:
    replies(monkeypatch, '```json\n{"is_question": true}\n```')
    with capture_logs() as logs:
        result = await runtime.run(SPEC, "What time is it?")
    assert result == runtime.Result(output=Label(is_question=True))
    assert [log["alias"] for log in logs if log["event"] == "llm.call"] == ["fast"]


@pytest.mark.anyio
async def test_one_retry_says_what_was_wrong(monkeypatch: pytest.MonkeyPatch) -> None:
    sent = replies(monkeypatch, '{"label": "yes"}', '{"is_question": false}')
    result = await runtime.run(SPEC, "Close the door.")
    assert result.output == Label(is_question=False)
    assert "is_question: Field required" in str(sent[1][-1]["content"])


@pytest.mark.anyio
async def test_a_second_miss_is_a_finding(monkeypatch: pytest.MonkeyPatch) -> None:
    replies(monkeypatch, "not json", "still not json")
    with capture_logs() as logs:
        result = await runtime.run(SPEC, "x")
    assert result.output is None
    assert result.finding is not None
    assert result.finding.startswith("No Label: the reply didn't fit after 2 tries")
    assert any(log["event"] == "agents.finding" for log in logs)


@pytest.mark.anyio
async def test_a_tool_runs_and_its_result_goes_back(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    sent = replies(monkeypatch, tool_call("clock", city="Oslo"), '{"time": "09:00"}')
    spec = runtime.Spec(
        name="timekeeper",
        alias="fast",
        instruction="Tell the time.",
        output=Time,
        tools=[clock],
    )
    result = await runtime.run(spec, "What time is it in Oslo?")
    assert result.output == Time(time="09:00")
    assert "09:00 in Oslo" in str(sent[1])


@pytest.mark.anyio
async def test_a_tool_loop_stops_at_the_call_limit(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    loop = [tool_call("weather", city="Oslo")] * (runtime.CALLS * 2)
    sent = replies(monkeypatch, *loop)
    spec = runtime.Spec(
        name="forecaster",
        alias="fast",
        instruction="Forecast.",
        output=Time,
        tools=[weather],
    )
    result = await runtime.run(spec, "Will it rain?")
    assert result.output is None
    assert result.finding == f"No Time: more than {runtime.CALLS} model calls"
    assert len(sent) == runtime.CALLS
    assert "rain in Oslo" in str(sent[1])


SOURCE = "The ferry leaves Pier 3 at 07:40."
SAID = '{"time": "07:40. The sources give no other time."}'  # two sentences
TOLD = runtime.Spec(
    name="ferry", alias="fast", instruction="Tell the time.", output=Time
)


def judged(*sources: list[int]) -> str:
    """The judge's reply: the sources that state each sentence in turn."""
    labels = [{"n": n, "sources": cited} for n, cited in enumerate(sources, 1)]
    return json.dumps({"sentences": labels})


@pytest.mark.anyio
async def test_a_grounded_reply_carries_its_score(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    sent = replies(monkeypatch, SAID, judged([1], [1]))
    result = await runtime.run(TOLD, "When?", facts=[SOURCE])
    assert result.output is not None
    assert result.grounding == 1.0
    judge = str(sent[1][-1]["content"])
    assert f'<source n="1">\n{SOURCE}\n</source>' in judge
    assert '<sentence n="1">07:40.</sentence>' in judge
    assert '<sentence n="2">The sources give no other time.</sentence>' in judge


@pytest.mark.anyio
async def test_an_ungrounded_reply_gets_one_retry(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    sent = replies(
        monkeypatch,
        SAID,
        judged([1], []),
        SAID,
        judged([1], [1]),
    )
    result = await runtime.run(TOLD, "When?", facts=[SOURCE])
    assert result.grounding == 1.0
    assert "The sources state only 50% of that answer" in str(sent[2][-1]["content"])


@pytest.mark.anyio
async def test_a_second_ungrounded_reply_is_a_finding(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # A made-up source states nothing, and neither does a sentence the judge skipped.
    replies(monkeypatch, SAID, judged([], []), SAID, judged([7]))
    with capture_logs() as logs:
        result = await runtime.run(TOLD, "When?", facts=[SOURCE])
    assert result == runtime.Result(
        finding="No Time: its sources state 0% of it after 2 tries", reason="ungrounded"
    )
    assert [log["reason"] for log in logs if log["event"] == "agents.finding"] == [
        "ungrounded"
    ]


@pytest.mark.anyio
async def test_a_failed_fact_check_is_a_finding_never_a_pass(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    replies(monkeypatch, SAID, "not json")
    result = await runtime.run(TOLD, "When?", facts=[SOURCE])
    assert result.output is None
    assert result.finding is not None
    assert result.finding.startswith("No Time: the fact-check failed")


@pytest.mark.anyio
async def test_the_fact_check_reads_every_string_in_a_reply(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    replies(monkeypatch, judged([1], [1]), judged([1]))
    nested = await grounding.check(
        '{"a": ["One. Two."], "b": {"c": "Three"}, "n": 3}', [SOURCE]
    )
    assert [s.text for s in nested.sentences] == ["One.", "Two.", "Three"]
    assert nested.score == pytest.approx(2 / 3)  # the judge skipped the third
    plain = await grounding.check("Not JSON at all.", [SOURCE])
    assert [s.text for s in plain.sentences] == ["Not JSON at all."]
