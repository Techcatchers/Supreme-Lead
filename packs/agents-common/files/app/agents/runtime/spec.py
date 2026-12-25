"""What every runtime adapter shares: an agent's spec, its result, and reading its reply. No
framework is imported here; the adapter in `__init__.py` is the only module that imports one."""

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import Any

from pydantic import BaseModel, ValidationError

from app.facades.logging import get_logger

TRIES = 2  # the reply, then one retry that says what was wrong
CALLS = (
    10  # model calls in one run at most: a model that keeps calling tools stops here
)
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
    finding: str | None = None  # why there's no output; it can quote the reply
    reason: str | None = (
        None  # the finding's kind, such as `output_unfit`: never quotes
    )
    grounding: float | None = (
        None  # the share of the output its facts state, when it had some
    )


class CallLimitError(Exception):
    """A run asked for more than `CALLS` model calls."""


def parse[T: BaseModel](output: type[T], reply: str) -> T | str:
    """The reply as the output model, or what was wrong with it."""
    text = reply.strip()
    if text.startswith("```"):  # some models fence their JSON
        text = text.split("\n", 1)[-1].removesuffix("```")
    try:
        return output.model_validate_json(text)
    except ValidationError as exc:
        return "; ".join(
            f"{'.'.join(map(str, e['loc'])) or 'reply'}: {e['msg']}"
            for e in exc.errors()
        )


def retry(error: str) -> str:
    return (
        f"That reply didn't fit the schema ({error}). Reply again with the JSON only."
    )


def reground(score: float) -> str:
    return (
        f"The sources state only {score:.0%} of that answer. Answer again with only what "
        "the sources state."
    )


def unfit(spec: Spec[Any], error: str) -> Result[Any]:
    return _finding(
        spec, f"the reply didn't fit after {TRIES} tries ({error})", "output_unfit"
    )


def over_limit(spec: Spec[Any]) -> Result[Any]:
    return _finding(spec, f"more than {CALLS} model calls", "call_limit")


def ungrounded(spec: Spec[Any], score: float) -> Result[Any]:
    return _finding(
        spec, f"its sources state {score:.0%} of it after {TRIES} tries", "ungrounded"
    )


def unchecked(spec: Spec[Any], why: str) -> Result[Any]:
    return _finding(spec, f"the fact-check failed ({why})", "fact_check_failed")


def _finding(spec: Spec[Any], why: str, reason: str) -> Result[Any]:
    """No output: logged, and returned for the caller to store, never raised."""
    _log.warning("agents.finding", agent=spec.name, reason=reason)
    return Result(finding=f"No {spec.output.__name__}: {why}", reason=reason)
