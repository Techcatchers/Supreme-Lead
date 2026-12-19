"""Everything setup asks: the prompts, or the same questions as JSON for a coding agent that asks
the user itself and then passes flags (`init_project.py --questions`)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import design
import init_project as ip
import rules


def prompt(question: str, options: dict[str, str] | None, default: str) -> str:
    if options:
        print(f"\n{question}:")
        for i, (value, label) in enumerate(options.items(), 1):
            print(f"  {i}) {value:<11} {label}{'  [default]' if value == default else ''}")
    raw = input(f"{'Choice' if options else question} [{default}]: ").strip() or default
    if options and raw.isdigit() and 1 <= int(raw) <= len(options):
        return list(options)[int(raw) - 1]
    if options and raw not in options:
        print(f"  '{raw}' is not an option; using {default}.")
        return default
    return raw


def ask_design(args: argparse.Namespace, ans: dict[str, str], interactive: bool) -> None:
    """Accent, neutrals, corners, font and the style (theme, density, tone, shape), for any UI; they
    become DESIGN.md (and tokens.css for Next.js)."""
    ans["accent"] = design.DEFAULT_ACCENT
    for key, _, _, default in design.QUESTIONS:
        ans[key] = default
    if ans["frontend"] == "none":
        return
    accent = args.accent or (
        prompt("Accent colour (hex)", None, design.DEFAULT_ACCENT) if interactive else design.DEFAULT_ACCENT
    )
    while not design.HEX.match(accent):
        if not interactive:
            sys.exit("--accent must be a hex colour such as #2563eb")
        accent = prompt("Accent colour, as #rrggbb", None, design.DEFAULT_ACCENT)
    ans["accent"] = accent.lower()
    for key, question, options, default in design.QUESTIONS:
        ans[key] = getattr(args, key) or (prompt(question, options, default) if interactive else default)


def collect(args: argparse.Namespace) -> dict[str, str]:
    interactive = not args.yes and sys.stdin.isatty()
    ans: dict[str, str] = {}
    name = args.name
    while interactive and not name:
        name = input("Project name: ").strip()
    if not name:
        sys.exit("--name is required in non-interactive mode")
    ans["name"] = name
    ask = lambda key, q, default: getattr(args, key) or (prompt(q, None, default) if interactive else default)  # noqa: E731
    ans["description"] = ask("description", "One-line description", f"{name}: describe the product in one line.")
    for key, question, options, default in ip.QUESTIONS:
        if not ip.applicable(key, ans):
            ans[key] = "no" if key == "docker" else "none"
            continue
        if key == "iac" and ans["cloud"] == "other":
            options = {k: v for k, v in options.items() if k != "terraform"}
            default = "other"
        value = getattr(args, key) or (prompt(question, options, default) if interactive else default)
        if value not in options:
            sys.exit(f"--{key} must be one of {', '.join(options)}")
        if value == "other":
            ans[f"{key}_other"] = getattr(args, f"{key}_other") or (
                prompt(f"Name the {key} choice", None, "TBD") if interactive else "TBD"
            )
        ans[key] = value
    ask_design(args, ans, interactive)
    if ans["iac"] == "terraform" and ans["docker"] == "no" and (ans["frontend"] != "none" or ans["backend"] != "none"):
        print("Note: the cloud runtimes run container images, so Docker is switched on.")
        ans["docker"] = "yes"
    cloud = ans["cloud"]
    ans["region"] = ask("region", "Region", ip.REGIONS.get(cloud, "")) if cloud in ip.CLOUDS else ""
    ans["cloud_account"] = (
        ask("cloud_account", ip.ACCOUNT_LABEL.get(cloud, "Cloud account"), f"<{cloud}-account>")
        if cloud in ip.CLOUDS
        else ""
    )
    slug = ip.slugify(name)
    # only GitHub's OIDC trust in the Terraform reads it; with another CI it keeps its placeholder
    github = ans["ci"] == "github"
    ans["github_repo"] = (
        ask("github_repo", "GitHub repo (owner/name)", f"<owner>/{slug}")
        if github
        else (args.github_repo or f"<owner>/{slug}")
    )
    ans["env_prefix"] = ask("env_prefix", "Env var prefix", slug.replace("-", "_").upper()[:12] + "_")
    ans["out"] = args.out or str(Path.home() / slug)
    ans["git"] = (
        "none" if args.no_git else (args.git or (prompt("Git", ip.GIT_OPTIONS, "commit") if interactive else "commit"))
    )
    working = rules.from_flags(args.rules_off, args.rule_text or [], args.rule or [], ans["docker"] == "yes")
    ans["rules"] = json.dumps(rules.review(working) if interactive else working)
    return ans


def questions() -> str:
    """Everything setup asks, for an agent that asks the user and then passes flags."""
    ask = lambda table: [{"flag": f"--{k}", "question": q, "options": o, "default": d} for k, q, o, d in table]  # noqa: E731
    return json.dumps(
        {
            "questions": ask(ip.QUESTIONS),
            "ui_style (frontend only)": ask(design.QUESTIONS),
            "asked_only_when": {
                "agents": "backend=fastapi",
                "design": "frontend=nextjs",
                "iac": "a cloud",
                "docker": "a frontend or a backend",
            },
            "free_text": [
                "--name (required)",
                "--description",
                "--accent #rrggbb",
                "--region",
                "--cloud-account",
                "--github-repo",
                "--env-prefix",
                "--out",
                "--git commit|init|none",
            ],
            "working_rules": [
                {"key": k, "text": t, "also_sets": rules.ENFORCED.get(k)} for k, t in rules.defaults(docker=True)
            ],
            "rewording_a_rule": "makes it the user's own: its also_sets goes too. Markdown like the defaults' bold lead-in is kept as typed.",
            "working_rule_flags": ["--rules-off KEY,KEY", "--rule-text KEY=TEXT", "--rule TEXT"],
            "then": "python3 init_project.py --yes --name <name> <flags>",
        },
        indent=1,
    )
