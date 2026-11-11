"""`init_project.py --selftest`: render pack combinations into temp dirs and check them."""

from __future__ import annotations

import json
import re
import tempfile
import tomllib
from pathlib import Path

import design
import init_project as ip


def check_output(out: Path, packs: list[str]) -> list[str]:
    problems = []
    for path in out.rglob("*"):
        if path.is_file() and ".git" not in path.parts:
            try:
                text = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            if re.search(r"@@[A-Z_ !=]+@@", text):
                problems.append(f"leftover template marker in {path.relative_to(out)}")
            if path.suffix == ".json":
                try:
                    json.loads(text)
                except json.JSONDecodeError as exc:
                    problems.append(f"invalid JSON {path.relative_to(out)}: {exc}")
            if path.suffix == ".toml":
                try:
                    tomllib.loads(text)
                except tomllib.TOMLDecodeError as exc:
                    problems.append(f"invalid TOML {path.relative_to(out)}: {exc}")
    for agent in (out / ".claude" / "agents").glob("*.md"):
        head = agent.read_text(encoding="utf-8").split("---")[1].strip().splitlines()
        if not head or any(not re.match(r"^([a-zA-Z]+:.*|  - \S.*)$", line) for line in head):
            problems.append(f"bad frontmatter in .claude/agents/{agent.name}")
    required_files = ["AGENTS.md", "CLAUDE.md", "PRODUCT.md", "CHANGELOG.md", "Makefile", ".claude/settings.json", "docs/SELF_REVIEW.md"]
    if (out / ".template.json").exists() and json.loads((out / ".template.json").read_text())["answers"]["frontend"] != "none":
        required_files.append("DESIGN.md")
    for required in required_files:
        if not (out / required).exists():
            problems.append(f"missing {required}")
    for pack in packs:
        for mk in (ip.HERE / "packs" / pack / "files" / "make").glob("*.mk"):
            if not (out / "make" / mk.name).exists():
                problems.append(f"missing make/{mk.name}")
    return problems


def run() -> int:
    base = {"name": "Self Test", "description": "Template self-test.", "github_repo": "acme/self-test", "env_prefix": "ST_",
            "region": "", "cloud_account": "", "git": "none",
            "accent": design.DEFAULT_ACCENT, "neutral": "zinc", "corners": "soft", "font": "geist"}
    combos = [
        {"frontend": "nextjs", "backend": "fastapi", "agents": "adk", "design": "impeccable", "cloud": "aws", "iac": "terraform", "docker": "yes", "region": "us-east-1"},
        {"frontend": "nextjs", "backend": "fastapi", "agents": "langgraph", "design": "none", "cloud": "gcp", "iac": "terraform", "docker": "yes", "region": "us-central1"},
        {"frontend": "nextjs", "backend": "none", "agents": "none", "design": "impeccable", "cloud": "azure", "iac": "terraform", "docker": "yes", "region": "eastus",
         "accent": "#f59e0b", "neutral": "stone", "corners": "sharp", "font": "dm-sans"},
        {"frontend": "none", "backend": "fastapi", "agents": "none", "design": "none", "cloud": "none", "iac": "none", "docker": "yes"},
        {"frontend": "none", "backend": "none", "agents": "none", "design": "none", "cloud": "none", "iac": "none", "docker": "no"},
        {"frontend": "other", "frontend_other": "Vite", "backend": "other", "backend_other": "Django", "agents": "none", "design": "none",
         "cloud": "other", "cloud_other": "Fly.io", "iac": "other", "iac_other": "Pulumi", "docker": "yes"},
    ]
    failures = len(contrast := design.selfcheck())
    print(f"[{'ok' if not contrast else 'FAIL'}] design contrast: every palette x accent{''.join(chr(10) + '      - ' + c for c in contrast)}")
    with tempfile.TemporaryDirectory() as tmp:
        for i, combo in enumerate(combos, 1):
            ans = {**base, **combo, "out": f"{tmp}/p{i}"}
            out = ip.generate(ans, run_git=False)
            problems = check_output(out, ip.packs_for(ans))
            print(f"[{'ok' if not problems else 'FAIL'}] combo {i}: {', '.join(ip.packs_for(ans)) or 'base only'}")
            for p in problems:
                print(f"      - {p}")
            failures += bool(problems)
    return 1 if failures else 0
