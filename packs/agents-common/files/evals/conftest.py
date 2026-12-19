"""Evals replay recorded model replies, so `make eval` needs no key, costs nothing and gives the same
result on every run. `make eval LIVE=1` calls the models `.env` names and records their replies in
`evals/recordings/`, one file per distinct call: review them, then commit them with the change that
made them. A call with no recording fails, naming `make eval LIVE=1`. `make eval-compare` compares
the last two runs.

Replay goes through the model facade's own path (LiteLLM's `mock_response`), so parsing, logging
and errors are the live ones. Each result is a line in `evals/out/<eval>.jsonl` (gitignored).
"""

import hashlib
import json
import os
import subprocess
from collections.abc import Callable, Iterator
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest
from pydantic import BaseModel

from app.facades import llm, tracing

LIVE = os.environ.get("LIVE") == "1"
RUN = datetime.now(UTC).isoformat(
    timespec="seconds"
)  # this run's name, for `make eval-compare`
HERE = Path(__file__).parent
RECORDINGS = HERE / "recordings"
OUT = HERE / "out"
# A reply's id and timestamps would churn the recordings.
_KEPT = ("model", "choices", "usage")


def _key(alias: str, messages: list[dict[str, Any]], kwargs: dict[str, Any]) -> str:
    """The same alias, messages and parameters give the same key, whatever model the alias names."""
    fmt = kwargs.get("response_format")
    if isinstance(fmt, type) and issubclass(fmt, BaseModel):
        fmt = fmt.model_json_schema()
    request = {"alias": alias, "messages": messages, **kwargs, "response_format": fmt}
    text = json.dumps(request, sort_keys=True, default=str)
    return hashlib.sha256(text.encode()).hexdigest()[:16]


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


@pytest.fixture(scope="session", autouse=True)
def traces() -> Iterator[None]:
    """Each case's run goes to OTEL_EXPORTER_OTLP_ENDPOINT when `.env` sets one (Phoenix with
    `make up`), replayed or live. Unset, as in CI, nothing is sent."""
    tracing.configure()
    yield
    tracing.shutdown()


@pytest.fixture(autouse=True)
def replay(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Iterator[None]:
    # Stand-ins: a replay never reads .env's models or keys, or reaches a model.
    if not LIVE:
        monkeypatch.setattr(llm, "DOTENV", tmp_path / "no.env")
        for alias in ("WORKHORSE", "EVERYDAY", "FAST"):
            monkeypatch.setenv(f"MODEL_{alias}", "anthropic/claude-replay")
            for suffix in ("_API_BASE", "_FALLBACK", "_FALLBACK_API_BASE"):
                monkeypatch.delenv(f"MODEL_{alias}{suffix}", raising=False)
        monkeypatch.setenv("ANTHROPIC_API_KEY", "replay")
    llm._config.cache_clear()
    router: Any = llm._config()[0]
    real = router.acompletion

    async def call(model: str, messages: list[dict[str, Any]], **kwargs: Any) -> Any:
        path = RECORDINGS / f"{_key(model, messages, kwargs)}.json"
        if LIVE:
            response = await real(model=model, messages=messages, **kwargs)
            dump = response.model_dump()
            reply = {
                "alias": model,
                "messages": messages,
                "response": {k: dump[k] for k in _KEPT},
            }
            RECORDINGS.mkdir(exist_ok=True)
            path.write_text(
                json.dumps(reply, indent=2, sort_keys=True) + "\n", encoding="utf-8"
            )
            return response
        if not path.exists():
            pytest.fail(
                f"No recording for this {model!r} call ({path.name}): run make eval LIVE=1"
            )
        recorded = json.loads(path.read_text(encoding="utf-8"))["response"]
        return await real(
            model=model, messages=messages, mock_response=recorded, **kwargs
        )

    monkeypatch.setattr(router, "acompletion", call)
    yield
    llm._config.cache_clear()


def _sha() -> str:
    run = subprocess.run(
        ["git", "rev-parse", "--short", "HEAD"],  # noqa: S607 (git from PATH, as make runs it)
        capture_output=True,
        text=True,
        check=False,
    )
    return run.stdout.strip() or "none"


def _hash(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()[:12]


@pytest.fixture
def results(request: pytest.FixtureRequest) -> Callable[..., None]:
    """`results(case_id, passed, alias=, prompt=, dataset=, **scores)` writes one result line."""
    name = request.path.stem.removeprefix("test_")
    sha, mode = _sha(), "live" if LIVE else "replay"

    def write(
        case_id: str,
        passed: bool,
        *,
        alias: str,
        prompt: str,
        dataset: Path,
        **scores: Any,
    ) -> None:
        row = {
            "eval": name,
            "case": case_id,
            "passed": passed,
            **scores,
            "alias": alias,
            "prompt_hash": _hash(prompt),
            "dataset_version": _hash(dataset.read_text(encoding="utf-8")),
            "git_sha": sha,
            "mode": mode,
            "run": RUN,
            "at": datetime.now(UTC).isoformat(timespec="seconds"),
        }
        OUT.mkdir(exist_ok=True)
        with (OUT / f"{name}.jsonl").open("a", encoding="utf-8") as out:
            out.write(json.dumps(row) + "\n")

    return write
