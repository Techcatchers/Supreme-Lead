"""`make eval-compare`: two runs side by side, and a regression fails it."""

import json
from pathlib import Path

import pytest

from evals import compare


def write(out: Path, run: str, mode: str, cases: dict[str, tuple[bool, float]]) -> None:
    with (out / "answer.jsonl").open("a", encoding="utf-8") as file:
        for case, (passed, grounding) in cases.items():
            row = {
                "eval": "answer",
                "case": case,
                "passed": passed,
                "grounding": grounding,
                "alias": "workhorse",
                "git_sha": "abc1234",
                "mode": mode,
                "run": run,
                "at": run,
            }
            file.write(json.dumps(row) + "\n")


def test_a_regression_is_named_and_fails(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    write(
        tmp_path,
        "2026-12-01T09:00:00+00:00",
        "live",
        {"a": (True, 0.9), "b": (False, 0.5)},
    )
    write(
        tmp_path,
        "2026-12-02T09:00:00+00:00",
        "live",
        {"a": (False, 0.4), "b": (True, 0.9)},
    )
    assert compare.main([], out=tmp_path) == 1
    report = capsys.readouterr().out
    assert "answer: 1/2 → 1/2 passed" in report
    assert "**Regressions:** `a`" in report
    assert "**Fixes:** `b`" in report
    assert "| grounding | 0.70 | 0.65 |" in report


def test_no_regression_passes_and_base_picks_the_run(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    write(tmp_path, "2026-12-01T09:00:00+00:00", "live", {"a": (False, 0.4)})
    write(tmp_path, "2026-12-02T09:00:00+00:00", "live", {"a": (True, 0.9)})
    write(tmp_path, "2026-12-03T09:00:00+00:00", "replay", {"a": (True, 0.9)})
    assert compare.main(["--base", "2026-12-01T09:00:00+00:00"], out=tmp_path) == 0
    assert "**Regressions:** none" in capsys.readouterr().out


def test_one_run_is_not_enough(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    write(tmp_path, "2026-12-01T09:00:00+00:00", "live", {"a": (True, 0.9)})
    assert compare.main([], out=tmp_path) == 0
    assert "not two runs to compare" in capsys.readouterr().out
