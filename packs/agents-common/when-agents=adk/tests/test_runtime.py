from typing import Any

import pytest
from pydantic import BaseModel
from structlog.testing import capture_logs

from app.agents import runtime
from app.facades import llm


class Label(BaseModel):
    is_question: bool


SPEC = runtime.Spec(
    name="labeller", alias="fast", instruction="Is the text a question?", output=Label
)


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


def replies(monkeypatch: pytest.MonkeyPatch, *texts: str) -> list[Any]:
    """The facade answers ADK with these replies in turn, through LiteLLM's mock path."""
    real, queue, sent = llm.acompletion, list(texts), []

    async def fake(alias: str, **params: Any) -> Any:
        sent.append(params["messages"])
        return await real(alias, mock_response=queue.pop(0), **params)

    monkeypatch.setattr(llm, "acompletion", fake)
    return sent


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
    retry = str(sent[1][-1]["content"])
    assert "is_question: Field required" in retry


@pytest.mark.anyio
async def test_a_second_miss_is_a_finding(monkeypatch: pytest.MonkeyPatch) -> None:
    replies(monkeypatch, "not json", "still not json")
    with capture_logs() as logs:
        result = await runtime.run(SPEC, "x")
    assert result.output is None
    assert result.finding is not None
    assert result.finding.startswith("The reply didn't fit Label")
    assert any(log["event"] == "agents.finding" for log in logs)
