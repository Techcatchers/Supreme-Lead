"""Compare two eval runs: `make eval-compare` sets each eval's last two runs side by side, and
`make eval-compare BASE=<run> HEAD=<run>` picks others (a run is named by when it started).

Each `make eval` adds its cases to `evals/out/<eval>.jsonl` (gitignored). For each eval this prints,
as Markdown for a PR, both runs' pass rates, the cases that went from passing to failing
(regressions) or back (fixes), and how each numeric score moved on average. It exits 1 on a
regression, so a script can gate on it. Compare a live run with the last live one: a replay gives
the recorded replies back, so it only shows that the code around the model still works.
"""

import argparse
import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

OUT = Path(__file__).parent / "out"
# Not scores: what identifies a row, and when and how it ran.
_META = {
    "eval",
    "case",
    "passed",
    "alias",
    "prompt_hash",
    "dataset_version",
    "git_sha",
    "mode",
    "at",
    "run",
}

type Row = dict[str, Any]


def runs(rows: list[Row]) -> dict[str, list[Row]]:
    """Rows by run, oldest first. Rows from before runs were named group by commit and mode."""
    grouped: dict[str, list[Row]] = defaultdict(list)
    for row in rows:
        grouped[row.get("run") or f"{row['git_sha']}/{row['mode']}"].append(row)
    return dict(sorted(grouped.items(), key=lambda run: run[1][0]["at"]))


def _scores(rows: list[Row]) -> dict[str, float]:
    values: dict[str, list[float]] = defaultdict(list)
    for row in rows:
        for key, value in row.items():
            if (
                key not in _META
                and isinstance(value, int | float)
                and not isinstance(value, bool)
            ):
                values[key].append(float(value))
    return {key: statistics.fmean(v) for key, v in values.items()}


def _label(name: str, rows: list[Row]) -> str:
    return f"`{name}` ({rows[0]['mode']}, {rows[0]['git_sha']})"


def compare(
    name: str, base: tuple[str, list[Row]], head: tuple[str, list[Row]]
) -> tuple[str, int]:
    """One eval's two runs as Markdown, and how many cases regressed."""
    before = {row["case"]: row for row in base[1]}
    after = {row["case"]: row for row in head[1]}
    shared = sorted(before.keys() & after.keys())
    regressed = [c for c in shared if before[c]["passed"] and not after[c]["passed"]]
    fixed = [c for c in shared if not before[c]["passed"] and after[c]["passed"]]
    passed = [sum(bool(r["passed"]) for r in rows) for rows in (base[1], head[1])]
    lines = [
        f"### {name}: {passed[0]}/{len(base[1])} → {passed[1]}/{len(head[1])} passed",
        f"From {_label(*base)} to {_label(*head)}.",
        "",
        f"- **Regressions:** {', '.join(f'`{c}`' for c in regressed) or 'none'}",
        f"- **Fixes:** {', '.join(f'`{c}`' for c in fixed) or 'none'}",
    ]
    if only := sorted(before.keys() ^ after.keys()):
        lines.append(f"- **In one run only:** {', '.join(f'`{c}`' for c in only)}")
    old, new = _scores(base[1]), _scores(head[1])
    if keys := sorted(old.keys() | new.keys()):
        lines += ["", "| Score (mean) | Before | After |", "|---|---|---|"]
        lines += [
            f"| {key} | {old.get(key, float('nan')):.2f} | {new.get(key, float('nan')):.2f} |"
            for key in keys
        ]
    return "\n".join(lines), len(regressed)


def main(argv: list[str] | None = None, out: Path = OUT) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n", 1)[0])
    parser.add_argument(
        "--base", help="the run to compare from (default: the second-last)"
    )
    parser.add_argument("--head", help="the run to compare to (default: the last)")
    args = parser.parse_args(argv)
    reports, regressions = [], 0
    for path in sorted(out.glob("*.jsonl")):
        rows = [
            json.loads(line)
            for line in path.read_text(encoding="utf-8").splitlines()
            if line
        ]
        by_run = runs(rows)
        names = list(by_run)
        head = args.head or (names[-1] if names else None)
        base = args.base or (names[-2] if len(names) > 1 else None)
        if base not in by_run or head not in by_run:
            reports.append(
                f"### {path.stem}: not two runs to compare (runs: {', '.join(names) or 'none'})"
            )
            continue
        report, count = compare(path.stem, (base, by_run[base]), (head, by_run[head]))
        reports.append(report)
        regressions += count
    sys.stdout.write(
        "\n\n".join(reports or ["No eval results yet: run `make eval` twice."]) + "\n"
    )
    return 1 if regressions else 0


if __name__ == "__main__":
    sys.exit(main())
