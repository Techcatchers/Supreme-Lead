"""Day-0 benchmark: a new project from `init_project.py` to green `make check` and `make audit`.

    python3 bench/day0.py                             # every preset: 1 cold run, then 3 warm
    python3 bench/day0.py --presets quickstart --warm 1

A cold run starts from a new, empty HOME, the way a first-time user starts: no uv, npm or pre-commit
caches and no global skills. The warm runs reuse that HOME. It needs what a new project needs: Python
3.14 with uv, git and the network, plus Node 26 and Terraform for the `full` preset. Each run's logs
and projects go to --out (a temporary directory by default); the summary is printed as Markdown.
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parent.parent
PRESETS = {
    "quickstart": "--frontend none --docker no --ci none --cloud none --iac none",
    "full": "",  # every default: ADK, Next.js, Impeccable, Docker, GitHub Actions, Terraform on AWS
    "langgraph": "--agents langgraph --frontend none --changelog no --docker no --ci github --cloud none --iac none",
}
LOCKS = {"uv.lock", "package-lock.json", "skills-lock.json"}


def timed(cmd: str, cwd: Path, env: dict, log: Path) -> tuple[float, bool, str]:
    start = time.perf_counter()
    p = subprocess.run(cmd, shell=True, cwd=cwd, env=env, capture_output=True, text=True)
    log.write_text(p.stdout + p.stderr)
    return round(time.perf_counter() - start, 1), p.returncode == 0, p.stdout + p.stderr


def inventory(proj: Path) -> dict:
    tracked = subprocess.run(["git", "ls-files"], cwd=proj, capture_output=True, text=True).stdout.split()
    own = [f for f in tracked if Path(f).name not in LOCKS and not f.startswith(".claude/skills/")]
    lines = sum((proj / f).read_text(errors="ignore").count("\n") for f in own if (proj / f).is_file())

    def n(path: str, pattern: str) -> int:
        f = proj / path
        return len(re.findall(pattern, f.read_text(), re.M)) if f.exists() else 0

    ci_jobs = 0
    for wf in (proj / ".github/workflows").glob("*.y*ml"):
        jobs = wf.read_text().split("\njobs:", 1)
        ci_jobs += len(re.findall(r"^  [A-Za-z0-9_-]+:\s*$", jobs[1], re.M)) if len(jobs) == 2 else 0
    targets: set[str] = set()
    for mk in [proj / "Makefile", *(proj / "make").glob("*.mk")]:
        targets |= set(re.findall(r"^([a-z][a-z0-9-]*):(?!=)", mk.read_text(), re.M))
    loaded = sum(len((proj / f).read_text()) for f in ("CLAUDE.md", "AGENTS.md", "docs/HANDOFF.md"))
    return {
        "files": len(own),
        "lines": lines,
        "hooks": n(".pre-commit-config.yaml", r"^\s*- id:"),
        "ci_jobs": ci_jobs,
        "import_contracts": n("pyproject.toml", r"^\[\[tool\.importlinter\.contracts\]\]"),
        "subagents": sum(f.startswith(".claude/agents/") and f.endswith(".md") for f in tracked),  # not Impeccable's
        "make_targets": len(targets),
        "session_tokens_est": round(loaded / 4),  # what CLAUDE.md loads into every session, at ~4 chars a token
    }


def run(preset: str, mode: str, home: Path, out: Path, env: dict) -> dict:
    proj, logs = out / f"{preset}-{mode}", out / "logs"
    shutil.rmtree(proj, ignore_errors=True)
    logs.mkdir(parents=True, exist_ok=True)
    tag = f"{preset}-{mode}"
    create = f"{sys.executable} {TEMPLATE / 'init_project.py'} --yes --name Demo --out {proj} {PRESETS[preset]}"
    r: dict = {"preset": preset, "mode": mode}
    r["create_s"], ok, _ = timed(create, out, env, logs / f"{tag}-create.log")  # render, make setup, first commit
    r["create_ok"] = ok and (proj / ".git").exists()
    r["check_s"], r["check_ok"], text = timed("make check", proj, env, logs / f"{tag}-check.log")
    r["tests"] = max((int(x) for x in re.findall(r"(\d+) passed", text)), default=0)
    r["coverage"] = (re.findall(r"^TOTAL\s.*?(\d+)%\s*$", text, re.M) or ["-"])[0]
    r["audit_s"], r["audit_ok"], _ = timed("make audit", proj, env, logs / f"{tag}-audit.log")
    return r | inventory(proj)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--presets", default=",".join(PRESETS), help=f"comma-separated: {', '.join(PRESETS)}")
    ap.add_argument("--warm", type=int, default=3, help="warm runs per preset, after its cold run")
    ap.add_argument("--out", type=Path, default=None, help="where projects and logs go")
    a = ap.parse_args()
    out = a.out or Path(tempfile.mkdtemp(prefix="day0-bench-"))
    rows = []
    for preset in a.presets.split(","):
        home = out / f"home-{preset}"
        shutil.rmtree(home, ignore_errors=True)
        home.mkdir(parents=True)
        (home / ".gitconfig").write_text("[user]\n\tname = Bench\n\temail = bench@example.invalid\n")
        env = {
            "HOME": str(home),
            "PATH": os.environ["PATH"],
            "TMPDIR": os.environ.get("TMPDIR", "/tmp"),
            "LANG": "en_US.UTF-8",
        }
        for mode in ["cold"] + [f"warm{i}" for i in range(1, a.warm + 1)]:
            rows.append(run(preset, mode, home, out, env))
            print(json.dumps(rows[-1]), file=sys.stderr)
    cols = ["preset", "mode", "create_s", "check_s", "audit_s", "tests", "coverage", "files", "lines", "hooks"]
    print("| " + " | ".join(cols) + " | green |\n|" + "---|" * (len(cols) + 1))
    for r in rows:
        green = "yes" if r["create_ok"] and r["check_ok"] and r["audit_ok"] else "**no**"
        print("| " + " | ".join(str(r[c]) for c in cols) + f" | {green} |")
    print(f"\nLogs and projects: {out}")
    return 0 if all(r["create_ok"] and r["check_ok"] and r["audit_ok"] for r in rows) else 1


if __name__ == "__main__":
    sys.exit(main())
