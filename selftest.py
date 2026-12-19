"""`init_project.py --selftest`: render pack combinations into temp dirs and check them."""

from __future__ import annotations

import json
import re
import tempfile
import tomllib
from pathlib import Path

import design
import init_project as ip
import rules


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
    required_files = [
        "AGENTS.md",
        "CLAUDE.md",
        "PRODUCT.md",
        "Makefile",
        ".claude/settings.json",
        "docs/SELF_REVIEW.md",
    ]
    ans = json.loads((out / ".template.json").read_text())["answers"]
    if ans["frontend"] != "none":
        required_files.append("DESIGN.md")
    if ans["changelog"] == "yes":
        required_files.append("CHANGELOG.md")
    else:  # no CHANGELOG.md, and no doc, pipeline or checklist that asks for one
        problems += [
            f"changelog=no but {p.relative_to(out)} mentions CHANGELOG"
            for p in out.rglob("*")
            if p.is_file() and ".git" not in p.parts and "CHANGELOG" in p.read_text(encoding="utf-8", errors="ignore")
        ]
    for required in required_files:
        if not (out / required).exists():
            problems.append(f"missing {required}")
    for pack in packs:
        for mk in (ip.HERE / "packs" / pack / "files" / "make").glob("*.mk"):
            if not (out / "make" / mk.name).exists():
                problems.append(f"missing make/{mk.name}")
    return problems + check_ci(out, packs) + check_style(out) + check_rules(out)


def check_style(out: Path) -> list[str]:
    """The theme's tokens, layout and toggle, and the shape's e2e, match the style chosen at start."""
    ans = json.loads((out / ".template.json").read_text())["answers"]
    if ans["frontend"] != "nextjs":
        return []
    web = out / "web"
    tokens = (web / "design-system" / "tokens.css").read_text(encoding="utf-8")
    layout = (web / "app" / "layout.tsx").read_text(encoding="utf-8")
    theme, problems = ans["theme"], []
    if ('[data-theme="dark"]' in tokens) != (theme != "light"):
        problems.append(f"tokens.css dark block wrong for theme={theme}")
    if ('[data-theme="light"]' in tokens) != (theme != "dark"):
        problems.append(f"tokens.css light block wrong for theme={theme}")
    if ('strategy="beforeInteractive"' in layout) != (theme == "both") or (
        web / "ui" / "theme-toggle.tsx"
    ).exists() != (theme == "both"):
        problems.append(f"theme script or toggle wrong for theme={theme}")
    if theme != "both" and f'data-theme="{theme}"' not in layout:
        problems.append(f"layout's data-theme isn't {theme}")
    if (web / "e2e" / "rows.spec.ts").exists() != (ans["shape"] == "app"):
        problems.append(f"the row-alignment e2e wrong for shape={ans['shape']}")
    return problems


def check_rules(out: Path) -> list[str]:
    """AGENTS.md lists exactly the chosen working rules, and a rule switched off leaves no text or permission behind."""
    ans = json.loads((out / ".template.json").read_text())["answers"]
    chosen = [tuple(r) for r in ans["rules"]]
    keys = {k for k, _ in chosen}
    agents, settings = (
        (out / "AGENTS.md").read_text(encoding="utf-8"),
        json.loads((out / ".claude/settings.json").read_text(encoding="utf-8")),
    )
    problems = [f"AGENTS.md is missing the rule {k}" for k, text in chosen if f"- {text}" not in agents]
    for key, text in rules.defaults(docker=ans["docker"] == "yes"):
        if key not in keys and text in agents:
            problems.append(f"{key} is off but AGENTS.md still has it")
        kind, patterns = rules.PERMISSIONS.get(key, ("", []))
        if key not in keys and any(p in settings["permissions"][kind] for p in patterns):
            problems.append(f"{key} is off but settings.json keeps its {kind} permissions")
        if key in keys and any(p not in settings["permissions"][kind] for p in patterns):
            problems.append(f"{key} is on but settings.json lacks its {kind} permissions")
    if ("vendor-neutral" in keys) != (
        "vendor-denylist" in (out / ".pre-commit-config.yaml").read_text(encoding="utf-8")
    ):
        problems.append(
            f"the vendor-denylist hook doesn't match vendor-neutral {'on' if 'vendor-neutral' in keys else 'off'}"
        )
    if "subagent-models" not in keys:
        problems += [
            f"subagent-models is off but {f.relative_to(out)} mentions Fable"
            for f in out.rglob("*.m[dk]")
            if "Fable" in f.read_text(encoding="utf-8")
        ]
    return problems


def check_ci(out: Path, packs: list[str]) -> list[str]:
    """Only the chosen provider's files exist, and each pack's jobs were merged into its pipeline."""
    ci = json.loads((out / ".template.json").read_text())["answers"]["ci"]
    roots = {"github": [".github"], "azure": ["azure-pipelines.yml", ".azuredevops"]}
    problems = [
        f"{root} present with ci={ci}"
        for provider, paths in roots.items()
        if provider != ci
        for root in paths
        if (out / root).exists()
    ]
    if ci not in ip.CI_FILES:
        return problems
    if not (out / ip.CI_FILES[ci]).exists():
        return [*problems, f"missing {ip.CI_FILES[ci]}"]
    pipeline = (out / ip.CI_FILES[ci]).read_text(encoding="utf-8")
    for pack in packs:
        frag = ip.HERE / "packs" / pack / "fragments" / f"ci-{ci}.yaml"
        first = frag.read_text(encoding="utf-8").strip().splitlines()[0] if frag.exists() else ""
        if first and first not in pipeline:
            problems.append(f"{pack}'s CI job missing from {ip.CI_FILES[ci]}")
    return problems


def run() -> int:
    base = {
        "name": "Self Test",
        "description": "Template self-test.",
        "github_repo": "acme/self-test",
        "env_prefix": "ST_",
        "region": "",
        "cloud_account": "",
        "git": "none",
        "changelog": "yes",
        "accent": design.DEFAULT_ACCENT,
        "neutral": "zinc",
        "corners": "soft",
        "font": "geist",
        "theme": "light",
        "density": "comfortable",
        "tone": "quiet",
        "shape": "app",
    }
    combos = [
        {
            "frontend": "nextjs",
            "backend": "fastapi",
            "agents": "adk",
            "design": "impeccable",
            "cloud": "aws",
            "iac": "terraform",
            "docker": "yes",
            "region": "us-east-1",
            "ci": "github",
        },
        {
            "frontend": "nextjs",
            "backend": "fastapi",
            "agents": "langgraph",
            "design": "none",
            "cloud": "gcp",
            "iac": "terraform",
            "docker": "yes",
            "region": "us-central1",
            "ci": "azure",
            "theme": "both",
            "density": "compact",
            "changelog": "no",
        },
        {
            "frontend": "nextjs",
            "backend": "none",
            "agents": "none",
            "design": "impeccable",
            "cloud": "azure",
            "iac": "terraform",
            "docker": "yes",
            "region": "eastus",
            "accent": "#f59e0b",
            "neutral": "stone",
            "corners": "sharp",
            "font": "dm-sans",
            "ci": "azure",
            "theme": "dark",
            "tone": "expressive",
            "shape": "site",
            "rules": json.dumps(
                rules.from_flags(
                    "keep-branches,subagent-models,approve-commits,vendor-neutral",
                    ["no-attribution=No AI attribution in commit messages."],
                    ["Write the test first."],
                    docker=True,
                )
            ),
        },
        {
            "frontend": "none",
            "backend": "fastapi",
            "agents": "none",
            "design": "none",
            "cloud": "none",
            "iac": "none",
            "docker": "yes",
            "ci": "none",
            "changelog": "no",
        },
        {
            "frontend": "none",
            "backend": "none",
            "agents": "none",
            "design": "none",
            "cloud": "none",
            "iac": "none",
            "docker": "no",
            "ci": "azure",
        },
        {
            "frontend": "other",
            "frontend_other": "Vite",
            "backend": "other",
            "backend_other": "Django",
            "agents": "none",
            "design": "none",
            "cloud": "other",
            "cloud_other": "Fly.io",
            "iac": "other",
            "iac_other": "Pulumi",
            "docker": "yes",
            "ci": "github",
            "changelog": "no",
        },
    ]
    failures = len(contrast := design.selfcheck())
    print(
        f"[{'ok' if not contrast else 'FAIL'}] design contrast: every palette x accent{''.join(chr(10) + '      - ' + c for c in contrast)}"
    )
    lone = sorted(
        {
            f.parent.parent.name
            for f in (ip.HERE / "packs").glob("*/fragments/ci-*.yaml")
            if any(not (f.parent / f"ci-{p}.yaml").exists() for p in ip.CI_FILES)
        }
    )
    failures += bool(lone)
    print(
        f"[{'ok' if not lone else 'FAIL'}] CI jobs: every pack writes one per provider{''.join(chr(10) + '      - ' + p for p in lone)}"
    )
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
