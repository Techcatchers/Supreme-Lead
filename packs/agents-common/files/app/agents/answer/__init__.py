"""The example agent: answers a question from the sources it's given, and only from them. The
runtime fact-checks every answer against the same sources (`run(..., facts=)`), so an answer they
don't state is retried once, then a finding, never returned as fact. Replace it with your own."""

from collections.abc import Sequence
from pathlib import Path

from pydantic import BaseModel

from app.agents.runtime import Result, Spec, run
from app.agents.runtime.grounding import sources as delimited

PROMPT = Path(__file__).with_name("prompt.md").read_text(encoding="utf-8")


class Answer(BaseModel):
    answer: str  # from the sources alone; empty when they don't answer the question
    found: bool  # whether the sources answer the question


SPEC = Spec(name="answer", alias="everyday", instruction=PROMPT, output=Answer)


async def answer(question: str, sources: Sequence[str]) -> Result[Answer]:
    text = f"{delimited(sources)}\n<question>\n{question}\n</question>"
    return await run(SPEC, text, facts=sources)
