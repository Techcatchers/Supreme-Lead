"""The example agent: it reads its sources delimited, and its answer is fact-checked against them."""

import pytest

from app.agents.answer import Answer, answer
from app.agents.runtime import Result
from tests.test_runtime import judged, replies

PICKUP = "Orders are picked up at Gate B."


@pytest.mark.anyio
async def test_an_answer_from_the_sources(monkeypatch: pytest.MonkeyPatch) -> None:
    said = '{"answer": "Orders are picked up at Gate B.", "found": true}'
    sent = replies(monkeypatch, said, judged([1]))
    result = await answer("Where is pickup?", [PICKUP])
    assert result == Result(
        output=Answer(answer="Orders are picked up at Gate B.", found=True),
        grounding=1.0,
    )
    asked = str(sent[0][-1]["content"])
    assert f'<source n="1">\n{PICKUP}\n</source>' in asked
    assert "<question>\nWhere is pickup?\n</question>" in asked


@pytest.mark.anyio
async def test_no_answer_has_nothing_to_check(monkeypatch: pytest.MonkeyPatch) -> None:
    sent = replies(monkeypatch, '{"answer": "", "found": false}')
    result = await answer("How much is a ticket?", [PICKUP])
    assert result == Result(output=Answer(answer="", found=False), grounding=1.0)
    assert len(sent) == 1  # no judge call
