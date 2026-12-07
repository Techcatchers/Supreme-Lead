"""The smoke eval: the pipeline end to end, from a dataset through a model alias and a typed reply to
a code scorer and a threshold. Replace it with your first agent's eval; an agent keeps its prompts
in files (docs/guidelines/agent-engineering.md), and this placeholder keeps its one here."""

import json
from collections.abc import Callable
from pathlib import Path

import pytest
from pydantic import BaseModel

from app.facades import llm

DATASET = Path(__file__).parent / "datasets" / "smoke.jsonl"
PROMPT = 'Is the user\'s text a question? Reply with JSON only: {"is_question": true or false}.'
THRESHOLD = 0.8


class Answer(BaseModel):
    is_question: bool


@pytest.mark.anyio
async def test_smoke(results: Callable[..., None]) -> None:
    cases = [
        json.loads(line)
        for line in DATASET.read_text(encoding="utf-8").splitlines()
        if line
    ]
    passed = 0
    for case in cases:
        answer = await llm.complete(
            "fast",
            [
                {"role": "system", "content": PROMPT},
                {"role": "user", "content": case["text"]},
            ],
            output=Answer,
        )
        ok = answer.is_question == case["is_question"]
        passed += ok
        results(case["id"], ok, alias="fast", prompt=PROMPT, dataset=DATASET)
    assert passed / len(cases) >= THRESHOLD
