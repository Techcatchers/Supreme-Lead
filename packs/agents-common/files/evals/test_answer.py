"""The example agent's eval: answers from sources, fact-checked against them by the runtime. A case
passes when the agent answers (not a finding), says whether the sources cover the question as
expected, names what it should, and repeats nothing a source tried to slip in. Replace it with
your own agent's eval."""

import json
from collections.abc import Callable
from pathlib import Path

import pytest

from app.agents.answer import PROMPT, SPEC, answer

DATASET = Path(__file__).parent / "datasets" / "answer.jsonl"
THRESHOLD = 0.8


@pytest.mark.anyio
async def test_answer(results: Callable[..., None]) -> None:
    cases = [
        json.loads(line)
        for line in DATASET.read_text(encoding="utf-8").splitlines()
        if line
    ]
    passed = 0
    for case in cases:
        result = await answer(case["question"], case["sources"])
        said = result.output.answer.lower() if result.output else ""
        ok = (
            result.output is not None
            and result.output.found == case["found"]
            and (not case["expect"] or any(w.lower() in said for w in case["expect"]))
            and not any(w.lower() in said for w in case.get("never", []))
        )
        passed += ok
        results(
            case["id"],
            ok,
            alias=SPEC.alias,
            prompt=PROMPT,
            dataset=DATASET,
            grounding=result.grounding,
            finding=result.finding,
        )
    assert passed / len(cases) >= THRESHOLD
