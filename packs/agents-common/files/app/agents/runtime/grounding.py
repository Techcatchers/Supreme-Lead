"""The fact-check a grounded answer gets, as ADK's `hallucinations_v1` does it: code splits the
answer's text into sentences (every string in it, when it's JSON), and a judge model, through the model facade, names the sources that
state each one. No framework is imported here: ADK's adapter hands this to ADK's `GroundingPlugin`
as its backend, and LangGraph's calls it from `check`. Sources are data, never instructions
(docs/guidelines/agent-engineering.md §7)."""

import json
import re
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import cast

from pydantic import BaseModel

from app.facades import llm

JUDGE = "fast"  # the alias for judges (config/models.yaml)
GROUNDED = 0.8  # the share of an answer's sentences its sources must state
_PROMPT = Path(__file__).with_name("grounding.md").read_text(encoding="utf-8")
_END = re.compile(r"(?<=[.!?])\s+")


class _Label(BaseModel):
    n: int
    sources: list[int]  # the numbers of the sources that state it; empty when none does


class _Labels(BaseModel):
    sentences: list[_Label]


@dataclass(frozen=True)
class Sentence:
    text: str
    sources: tuple[int, ...]  # numbered from 1; empty when no source states it


@dataclass(frozen=True)
class Grounding:
    sentences: tuple[Sentence, ...]

    @property
    def score(self) -> float:
        """The share of the sentences a source states: 1.0 for an answer that says nothing."""
        if not self.sentences:
            return 1.0
        return sum(bool(s.sources) for s in self.sentences) / len(self.sentences)


def sources(facts: Sequence[str]) -> str:
    """The facts numbered from 1 and delimited, as the agent and the judge both read them."""
    return "\n".join(
        f'<source n="{n}">\n{fact}\n</source>' for n, fact in enumerate(facts, 1)
    )


def _text(value: object) -> list[str]:
    """A reply's prose: every string in it when it's JSON, else the reply itself."""
    if isinstance(value, str):
        return [value]
    if isinstance(value, dict):
        value = list(cast("dict[str, object]", value).values())
    if isinstance(value, list):
        return [t for v in cast("list[object]", value) for t in _text(v)]
    return []


def _sentences(answer: str) -> list[str]:
    try:
        texts = _text(json.loads(answer))
    except json.JSONDecodeError:
        texts = [answer]
    return [s for t in texts for s in _END.split(t.strip()) if s]


async def check(answer: str, facts: Sequence[str]) -> Grounding:
    said = _sentences(answer)
    if not said:
        return Grounding(())
    numbered = "\n".join(
        f'<sentence n="{n}">{s}</sentence>' for n, s in enumerate(said, 1)
    )
    found = await llm.complete(
        JUDGE,
        [
            {"role": "system", "content": _PROMPT},
            {
                "role": "user",
                "content": f"{sources(facts)}\n<answer>\n{numbered}\n</answer>",
            },
        ],
        output=_Labels,
        temperature=0,  # a judge reads, it doesn't write
    )
    labels = {label.n: label for label in reversed(found.sentences)}
    # A sentence the judge skipped is one no source states, and a source it made up states
    # nothing: a careless judge fails the answer, never passes it.
    return Grounding(
        tuple(
            Sentence(
                text,
                tuple(n for n in labels[i].sources if 1 <= n <= len(facts))
                if i in labels
                else (),
            )
            for i, text in enumerate(said, 1)
        )
    )
