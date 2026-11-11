#!/usr/bin/env python3
"""Create a new project from this template (standard library only).

Usage:
  python3 init_project.py                          # interactive: asks the name first, creates ~/<name>
  python3 init_project.py --name "Acme" --yes      # defaults for the rest, then `make setup`
  python3 init_project.py --name "Acme" --yes --out ~/Work/acme --no-setup
  python3 init_project.py --selftest               # render pack combinations and check them
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

TEMPLATE_VERSION = "0.1.0-dev.1"
HERE = Path(__file__).resolve().parent
CLOUDS = ("aws", "gcp", "azure")
REGIONS = {"aws": "us-east-1", "gcp": "us-central1", "azure": "eastus"}
ACCOUNT_LABEL = {"aws": "AWS account id", "gcp": "GCP project id", "azure": "Azure subscription id"}

# (key, question, options, default). Order matters: later questions depend on earlier answers.
QUESTIONS: list[tuple[str, str, dict[str, str], str]] = [
    ("frontend", "Frontend framework", {"nextjs": "Next.js 16 static export (App Router, React 19, Tailwind v4)", "none": "No frontend", "other": "Something else (you'll configure it)"}, "nextjs"),
    ("backend", "Backend framework", {"fastapi": "FastAPI (Python 3.14, uv, Pydantic v2)", "none": "No backend", "other": "Something else (you'll configure it)"}, "fastapi"),
    ("agents", "AI agent framework", {"adk": "Google ADK + LiteLLM model facade + evals", "langgraph": "LangGraph + LiteLLM model facade + evals", "none": "No AI agents", "other": "Something else (you'll configure it)"}, "adk"),
    ("design", "Design skill for Claude Code", {"impeccable": "Impeccable 4.8.0 (design gate, hooks)", "none": "No design skill"}, "impeccable"),
    ("cloud", "Cloud", {"aws": "AWS (S3 + CloudFront site, App Runner, RDS)", "gcp": "Google Cloud (Cloud Storage + Cloud CDN site, Cloud Run, Cloud SQL)", "azure": "Azure (Storage + Front Door site, Container Apps, PostgreSQL)", "none": "No cloud yet", "other": "Something else (you'll configure it)"}, "aws"),
    ("iac", "Infrastructure as code", {"terraform": "Terraform (OpenTofu-compatible)", "none": "No IaC", "other": "Something else (you'll configure it)"}, "terraform"),
    ("docker", "Docker (Dockerfiles + docker compose for local dev)", {"yes": "Containerise the services", "no": "No Docker"}, "yes"),
]
# Third-party skills every project gets: the global copy (~/.claude/skills) if present, else a project copy.
REQUIRED_SKILLS = {"security-audit": "cloudflare/security-audit-skill", "web-design-guidelines": "vercel-labs/agent-skills"}
SKILLS_CLI = "skills@1.7.6"
LABELS = {"nextjs": "Next.js", "fastapi": "FastAPI", "adk": "Google ADK", "langgraph": "LangGraph", "impeccable": "Impeccable",
          "aws": "AWS", "gcp": "Google Cloud", "azure": "Azure", "terraform": "Terraform"}


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-") or "project"


def applicable(key: str, answers: dict[str, str]) -> bool:
    """A question applies only when its prerequisites hold."""
    rules = {
        "agents": answers.get("backend") == "fastapi",
        "design": answers.get("frontend") == "nextjs",
        "iac": answers.get("cloud") not in (None, "none"),
        "docker": answers.get("frontend") != "none" or answers.get("backend") != "none",
    }
    return rules.get(key, True)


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
    for key, question, options, default in QUESTIONS:
        if not applicable(key, ans):
            ans[key] = "no" if key == "docker" else "none"
            continue
        if key == "iac" and ans["cloud"] == "other":
            options = {k: v for k, v in options.items() if k != "terraform"}
            default = "other"
        value = getattr(args, key) or (prompt(question, options, default) if interactive else default)
        if value not in options:
            sys.exit(f"--{key} must be one of {', '.join(options)}")
        if value == "other":
            ans[f"{key}_other"] = getattr(args, f"{key}_other") or (prompt(f"Name the {key} choice", None, "TBD") if interactive else "TBD")
        ans[key] = value
    if ans["iac"] == "terraform" and ans["docker"] == "no" and (ans["frontend"] != "none" or ans["backend"] != "none"):
        print("Note: the cloud runtimes run container images, so Docker is switched on.")
        ans["docker"] = "yes"
    cloud = ans["cloud"]
    ans["region"] = ask("region", "Region", REGIONS.get(cloud, "")) if cloud in CLOUDS else ""
    ans["cloud_account"] = ask("cloud_account", ACCOUNT_LABEL.get(cloud, "Cloud account"), f"<{cloud}-account>") if cloud in CLOUDS else ""
    slug = slugify(name)
    ans["github_repo"] = ask("github_repo", "GitHub repo (owner/name)", f"<owner>/{slug}")
    ans["env_prefix"] = ask("env_prefix", "Env var prefix", slug.replace("-", "_").upper()[:12] + "_")
    ans["out"] = args.out or str(Path.home() / slug)
    ans["git"] = "no" if args.no_git else "yes"
    return ans


def packs_for(ans: dict[str, str]) -> list[str]:
    packs = []
    if ans["frontend"] == "nextjs":
        packs.append("frontend-nextjs")
    if ans["backend"] == "fastapi":
        packs.append("backend-fastapi")
    if ans["agents"] in ("adk", "langgraph"):
        packs.append("agents-common")
    if ans["design"] == "impeccable":
        packs.append("design-impeccable")
    if ans["docker"] == "yes" and (ans["frontend"] == "nextjs" or ans["backend"] == "fastapi"):
        packs.append("docker")
    if ans["iac"] == "terraform" and ans["cloud"] in CLOUDS:
        packs += ["iac-terraform", f"iac-terraform-{ans['cloud']}"]
    return packs


def flags_for(ans: dict[str, str]) -> set[str]:
    flags = set()
    for key, *_ in QUESTIONS:
        value = ans[key]
        if key == "docker":
            if value == "yes":
                flags.add("docker")
        elif value == "other":
            flags.add(f"{key}=other")
        elif value != "none":
            flags |= {key, f"{key}={value}"}
    return flags


def tokens_for(ans: dict[str, str], extra_tasks: list[str]) -> dict[str, str]:
    chosen = [f"{k}: {ans.get(k + '_other') or LABELS.get(ans[k], ans[k])}" for k, *_ in QUESTIONS if ans[k] not in ("none", "no")]
    return {
        "PROJECT_NAME": ans["name"],
        "PROJECT_SLUG": slugify(ans["name"]),
        "PROJECT_DESCRIPTION": ans["description"].replace('"', "'").replace("\n", " "),
        "ENV_PREFIX": ans["env_prefix"],
        "REGION": ans["region"],
        "CLOUD": ans["cloud"] if ans["cloud"] in CLOUDS else "",
        "CLOUD_ACCOUNT": ans["cloud_account"],
        "GITHUB_REPO": ans["github_repo"],
        "DATE": dt.date.today().isoformat(),
        "TEMPLATE_VERSION": TEMPLATE_VERSION,
        "CHOICES": "; ".join(chosen) or "docs only",
        "AGENTS_FRAMEWORK": LABELS.get(ans["agents"], ""),
        "EXTRA_TASKS": "\n".join(extra_tasks),
    }


def render(text: str, flags: set[str], tokens: dict[str, str], source: str) -> str:
    def holds(cond: str) -> bool:
        return (cond[1:] not in flags) if cond.startswith("!") else (cond in flags)

    text = re.sub(r"@@IF (!?[\w=.-]+)@@([^\n]*?)@@ENDIF_INLINE@@", lambda m: m.group(2) if holds(m.group(1)) else "", text)
    out, stack = [], []
    for line in text.splitlines(keepends=True):
        stripped = line.strip()
        if m := re.fullmatch(r"@@IF (!?[\w=.-]+)@@", stripped):
            stack.append(holds(m.group(1)))
        elif stripped == "@@ENDIF@@":
            stack.pop()
        elif all(stack):
            out.append(line)
    if stack:
        raise ValueError(f"{source}: unclosed @@IF")
    text = "".join(out)
    for key, value in tokens.items():
        text = text.replace(f"@@{key}@@", value)
    if left := re.findall(r"@@[A-Z_]+@@", text.replace("# @@PRECOMMIT_REPOS@@", "").replace("# @@CI_JOBS@@", "")):
        raise ValueError(f"{source}: unresolved tokens {sorted(set(left))}")
    return text


def copy_tree(src: Path, dst: Path, flags: set[str], tokens: dict[str, str], written: set[Path]) -> None:
    for path in sorted(src.rglob("*")):
        if path.is_dir() or path.name == ".DS_Store":
            continue
        target = dst / path.relative_to(src)
        if target in written:
            raise ValueError(f"{target} is provided by more than one pack")
        target.parent.mkdir(parents=True, exist_ok=True)
        try:
            target.write_text(render(path.read_text(encoding="utf-8"), flags, tokens, str(path)), encoding="utf-8")
        except UnicodeDecodeError:
            shutil.copy2(path, target)
        written.add(target)


def merge(a: object, b: object) -> object:
    if isinstance(a, dict) and isinstance(b, dict):
        return {**a, **{k: merge(a[k], v) if k in a else v for k, v in b.items()}}
    if isinstance(a, list) and isinstance(b, list):
        seen = {json.dumps(x, sort_keys=True) for x in a}
        return a + [x for x in b if json.dumps(x, sort_keys=True) not in seen]
    return b


def apply_fragments(out: Path, packs: list[str], flags: set[str], tokens: dict[str, str]) -> None:
    json_targets = {"vscode-settings.json": ".vscode/settings.json", "vscode-extensions.json": ".vscode/extensions.json",
                    "vscode-launch.json": ".vscode/launch.json", "claude-settings.json": ".claude/settings.json"}
    blocks: dict[str, list[str]] = {"precommit.yaml": [], "ci-jobs.yaml": []}
    for pack in packs:
        frag_dir = HERE / "packs" / pack / "fragments"
        for frag in sorted(frag_dir.glob("*")) if frag_dir.exists() else []:
            text = render(frag.read_text(encoding="utf-8"), flags, tokens, str(frag))
            if frag.name in ("gitignore", "env.example"):
                target = out / (".gitignore" if frag.name == "gitignore" else ".env.example")
                target.write_text(target.read_text(encoding="utf-8") + "\n" + text, encoding="utf-8")
            elif frag.name in blocks:
                blocks[frag.name].append(text.rstrip("\n") + "\n")
            elif frag.name in json_targets:
                target = out / json_targets[frag.name]
                merged = merge(json.loads(target.read_text(encoding="utf-8")), json.loads(text))
                target.write_text(json.dumps(merged, indent=2) + "\n", encoding="utf-8")
            else:
                raise ValueError(f"unknown fragment {frag}")
    for name, marker, target in (("precommit.yaml", "# @@PRECOMMIT_REPOS@@\n", ".pre-commit-config.yaml"),
                                 ("ci-jobs.yaml", "# @@CI_JOBS@@\n", ".github/workflows/ci.yml")):
        path = out / target
        path.write_text(path.read_text(encoding="utf-8").replace(marker, "\n".join(blocks[name])), encoding="utf-8")


def other_adrs(ans: dict[str, str], out: Path) -> list[str]:
    """For 'other' choices: write a proposed ADR and return HANDOFF tasks."""
    tasks, n = [], 1
    for key, *_ in QUESTIONS:
        if ans[key] != "other":
            continue
        choice = ans[f"{key}_other"]
        path = out / "docs" / "adr" / f"{n:04d}-{key}-{slugify(choice)}.md"
        path.write_text(
            f"# {n:04d}: Use {choice} for the {key} (proposed)\n\n**Status:** Proposed, chosen at project setup on {dt.date.today()}. "
            f"The template has no {choice} pack yet.\n\n## To do (`architect`, then the devs)\n"
            f"1. Confirm the choice and its alternatives.\n2. Set up the tooling to the same standard as the other guidelines: "
            f"formatter, linter, type checker, tests, facades, the 400-line cap, pre-commit hooks, a CI job, VS Code settings, and a Claude rule and guideline.\n"
            f"3. Add `make` targets (`make/{key}.mk`) to setup, lint, typecheck and test, plus a Dockerfile and a compose service if it runs as a service.\n"
            f"4. Consider contributing it back as `project-template/packs/{key}-{slugify(choice)}`.\n",
            encoding="utf-8")
        tasks.append(f"- **Configure {choice} ({key}):** see `docs/adr/{path.name}`.")
        n += 1
    return tasks


def generate(ans: dict[str, str], *, run_git: bool = True) -> Path:
    out = Path(ans["out"]).expanduser().resolve()
    if out.exists() and any(p.name != ".DS_Store" for p in out.iterdir()):
        sys.exit(f"{out} is not empty; choose another --out")
    out.mkdir(parents=True, exist_ok=True)
    packs, flags = packs_for(ans), flags_for(ans)
    (out / "docs" / "adr").mkdir(parents=True, exist_ok=True)
    tokens = tokens_for(ans, other_adrs(ans, out))
    written: set[Path] = set()
    copy_tree(HERE / "base", out, flags, tokens, written)
    for pack in packs:
        root = HERE / "packs" / pack
        copy_tree(root / "files", out, flags, tokens, written)
        for cond_dir in sorted(root.glob("when-*")):
            if cond_dir.name.removeprefix("when-") in flags:
                copy_tree(cond_dir, out, flags, tokens, written)
    apply_fragments(out, packs, flags, tokens)
    meta = {"template_version": TEMPLATE_VERSION, "generated": dt.datetime.now(dt.UTC).isoformat(timespec="seconds"),
            "answers": {k: v for k, v in ans.items() if k != "out"}, "packs": packs}
    (out / ".template.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    if run_git and ans["git"] == "yes" and shutil.which("git"):
        subprocess.run(["git", "init", "-q", str(out)], check=True)  # noqa: S603, S607  (no commit: the user decides)
    return out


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
    for required in ("AGENTS.md", "CLAUDE.md", "CHANGELOG.md", "Makefile", ".claude/settings.json", "docs/SELF_REVIEW.md"):
        if not (out / required).exists():
            problems.append(f"missing {required}")
    for pack in packs:
        for mk in (HERE / "packs" / pack / "files" / "make").glob("*.mk"):
            if not (out / "make" / mk.name).exists():
                problems.append(f"missing make/{mk.name}")
    return problems


def ensure_skills(out: Path) -> dict[str, str]:
    """Give the project each required skill: use the global copy when there is one, else copy it in."""
    where = {}
    for name, repo in REQUIRED_SKILLS.items():
        if (Path.home() / ".claude" / "skills" / name / "SKILL.md").exists():
            where[name] = "global"
            continue
        cmd = ["npx", "--yes", SKILLS_CLI, "add", repo, "--skill", name, "--agent", "claude-code", "--yes", "--copy"]
        if subprocess.run(cmd, cwd=out, capture_output=True, text=True, check=False).returncode or not (out / ".claude" / "skills" / name / "SKILL.md").exists():  # noqa: S603
            sys.exit(f"Could not install the {name} skill into {out}. Run this there, then continue:\n  {' '.join(cmd)}")
        where[name] = "project"
    lock = out / "skills-lock.json"
    if lock.exists():  # keep the end-of-file hook quiet
        lock.write_text(lock.read_text(encoding="utf-8").rstrip("\n") + "\n", encoding="utf-8")
    return where


def selftest() -> int:
    base = {"name": "Self Test", "description": "Template self-test.", "github_repo": "acme/self-test", "env_prefix": "ST_",
            "region": "", "cloud_account": "", "git": "no"}
    combos = [
        {"frontend": "nextjs", "backend": "fastapi", "agents": "adk", "design": "impeccable", "cloud": "aws", "iac": "terraform", "docker": "yes", "region": "us-east-1"},
        {"frontend": "nextjs", "backend": "fastapi", "agents": "langgraph", "design": "none", "cloud": "gcp", "iac": "terraform", "docker": "yes", "region": "us-central1"},
        {"frontend": "nextjs", "backend": "none", "agents": "none", "design": "impeccable", "cloud": "azure", "iac": "terraform", "docker": "yes", "region": "eastus"},
        {"frontend": "none", "backend": "fastapi", "agents": "none", "design": "none", "cloud": "none", "iac": "none", "docker": "yes"},
        {"frontend": "none", "backend": "none", "agents": "none", "design": "none", "cloud": "none", "iac": "none", "docker": "no"},
        {"frontend": "other", "frontend_other": "Vite", "backend": "other", "backend_other": "Django", "agents": "none", "design": "none",
         "cloud": "other", "cloud_other": "Fly.io", "iac": "other", "iac_other": "Pulumi", "docker": "yes"},
    ]
    failures = 0
    with tempfile.TemporaryDirectory() as tmp:
        for i, combo in enumerate(combos, 1):
            ans = {**base, **combo, "out": f"{tmp}/p{i}"}
            out = generate(ans, run_git=False)
            problems = check_output(out, packs_for(ans))
            print(f"[{'ok' if not problems else 'FAIL'}] combo {i}: {', '.join(packs_for(ans)) or 'base only'}")
            for p in problems:
                print(f"      - {p}")
            failures += bool(problems)
    return 1 if failures else 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--selftest", action="store_true", help="render pack combinations into temp dirs and check them")
    parser.add_argument("--yes", action="store_true", help="accept defaults for anything not given as a flag")
    parser.add_argument("--no-git", action="store_true", help="don't run git init")
    parser.add_argument("--no-setup", action="store_true", help="don't run `make setup` after creating the project")
    for opt in ("name", "description", "out", "region", "cloud_account", "github_repo", "env_prefix"):
        parser.add_argument(f"--{opt.replace('_', '-')}", dest=opt)
    for key, _, options, _ in QUESTIONS:
        parser.add_argument(f"--{key}", choices=list(options))
        parser.add_argument(f"--{key}-other", dest=f"{key}_other", help=f"name of the 'other' {key} choice")
    args = parser.parse_args()
    if args.selftest:
        return selftest()
    ans = collect(args)
    interactive = not args.yes and sys.stdin.isatty()
    missing = [n for n in REQUIRED_SKILLS if not (Path.home() / ".claude" / "skills" / n / "SKILL.md").exists()]
    if missing and not shutil.which("npx"):
        sys.exit(f"Node.js (npx) is needed to add the {', '.join(missing)} skill(s) to the project. Install Node 24, or the skills globally.")
    print(f"\nAbout to create {ans['out']}\n  {tokens_for(ans, [])['CHOICES']}")
    if interactive and input("Create it? [Y/n]: ").strip().lower() in ("n", "no"):
        return 1
    out = generate(ans)
    skills = ensure_skills(out)
    meta_path = out / ".template.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    meta["skills"] = skills
    meta_path.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    print(f"\nCreated {out}\n  packs:  {', '.join(packs_for(ans)) or 'base only'}\n  skills: {', '.join(f'{k} ({v})' for k, v in skills.items())}")
    setup = not args.no_setup and (not interactive or input("\nRun `make setup` now (dependencies, git hooks)? [Y/n]: ").strip().lower() not in ("n", "no"))
    if setup and subprocess.run(["make", "setup"], cwd=out, check=False).returncode:  # noqa: S603, S607
        print(f"\n`make setup` failed (output above). Fix it, then run it again in {out}.")
        return 1
    print(f"\nNext:\n  cd {out}\n  {'' if setup else 'make setup && '}make check\n  claude    # CLAUDE.md, the subagents, the rules and the self-review are ready\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
