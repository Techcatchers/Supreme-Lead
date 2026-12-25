"""`init_project.py --selftest`: render pack combinations into temp dirs and check them."""

from __future__ import annotations

import importlib.util
import json
import os
import re
import shutil
import sys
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
    guard_hooked = any(
        rules.GUARD in hook["command"]
        for matcher in settings.get("hooks", {}).get("PreToolUse", [])
        for hook in matcher["hooks"]
    )
    if ("guard-destructive" in keys) != (guard_hooked and (out / rules.GUARD).exists()):
        problems.append(
            f"the guard hook and its file don't match guard-destructive {'on' if 'guard-destructive' in keys else 'off'}"
        )
    if "subagent-models" not in keys:
        problems += [
            f"subagent-models is off but {f.relative_to(out)} mentions Fable"
            for f in out.rglob("*.m[dk]")
            if "Fable" in f.read_text(encoding="utf-8")
        ]
    return problems


# The destructive-command guard (base/.claude/hooks/guard.py): what it must refuse, ask about, and let through.
GUARD_CASES: dict[str | None, list[str]] = {
    "deny": [
        "rm -rf /",
        "rm -rf ~",
        "rm -rf ~/",
        "rm -rf $HOME/*",
        "sudo rm -rf / --no-preserve-root",
        "bash -c 'rm -rf ~/'",
        "dd if=/dev/zero of=/dev/sda bs=1M",
        "mkfs.ext4 /dev/sdb1",
        "diskutil eraseDisk APFS Blank disk2",
        "echo x > /dev/disk2",
        "chmod -R 777 /",
        ":(){ :|:& };:",
    ],
    "ask": [
        "rm -rf ../other-project",
        "rm -rf /usr/local/lib",
        "rm -rf .",
        "rm -rf *",
        "cd web && rm -rf ../app",
        "sudo -E rm -rf /var/lib/postgresql",
        "git ls-files | xargs rm -rf",
        "find . -name '*.pyc' -delete",
        "find . -type d -exec rm -rf {} +",
        "git push --force",
        "git push origin main --force",
        "git push -f origin feature/x",
        "git push origin +main",
        "git push origin :feature/x",
        "git push --force-with-lease",
        "git -C ../repo push --mirror",
        "env FOO=1 git push -fu origin x",
        "git reset --hard HEAD~3",
        "git clean -fdx",
        "git checkout -- .",
        "git checkout .",
        "git restore src/app.py",
        "git branch -D feature/x",
        "git stash drop",
        "git stash clear",
        "git filter-repo --path secrets.txt --invert-paths",
        "git reflog expire --expire=now --all",
        "git gc --prune=now",
        "make build && git push --force",
        "sh -c 'git reset --hard'",
        "eval 'git clean -fd'",
        "terraform destroy",
        "terraform -chdir=infra/terraform/aws apply -auto-approve",
        "terraform apply -destroy",
        "terraform state rm aws_s3_bucket.site",
        "tofu destroy",
        "docker system prune -af",
        "docker volume rm demo_db",
        "docker compose down -v",
        "docker-compose down --volumes",
        "psql -c 'DROP TABLE users'",
        "sqlite3 app.db 'drop table events'",
        'mysql -e "TRUNCATE TABLE orders"',
        "uv run alembic downgrade base",
        "aws s3 rm s3://bucket --recursive",
        "aws s3 rb s3://bucket --force",
        "gcloud compute instances delete vm-1",
        "az group delete -n rg-demo",
        "kubectl delete namespace prod",
        "helm uninstall api",
        "gh repo delete acme/site --yes",
    ],
    None: [
        "rm -rf node_modules",
        "rm -rf web/.next web/out .venv",
        "rm -rf /tmp/build-cache",
        "rm file.txt",
        "rm -f .coverage",
        "ls -la",
        "grep -rn TODO app",
        "git status",
        "git log --oneline -5",
        "git push",
        "git push -u origin feature/x",
        "git commit --amend",
        "git rebase main",
        "git reset HEAD~1",
        "git restore --staged app.py",
        "git checkout -b feature/y",
        "git checkout main",
        "git branch -a",
        "git stash push -m wip",
        "git clean -n",
        "terraform init -backend=false",
        "terraform plan",
        "terraform fmt -recursive",
        "docker build -t api .",
        "docker compose up -d",
        "docker compose down",
        "docker volume ls",
        "find . -name '*.py'",
        "make check",
        "uv run pytest -q",
        "npm ci",
        "npx prettier --check .",
        "psql -c 'select 1'",
        "aws s3 ls",
        "kubectl get pods",
        "gh pr create --title 'remove the old banner'",
        "gh pr merge 3 --merge",
        "git commit -m 'drop table support; rm -rf /'",
        "echo 'rm -rf /'",
        "cat > notes.md <<'EOF'\ngit reset --hard\nrm -rf /\nEOF",
        "python3 -c \"print('terraform destroy')\"",
    ],
}


def check_guard() -> list[str]:
    """Every case gets the decision the table expects: deny, ask, or none."""
    spec = importlib.util.spec_from_file_location("guard", ip.HERE / "base" / rules.GUARD)
    assert spec and spec.loader
    guard = importlib.util.module_from_spec(spec)
    sys.dont_write_bytecode, was = True, sys.dont_write_bytecode  # no __pycache__ in base/: it'd be copied
    try:
        spec.loader.exec_module(guard)
    finally:
        sys.dont_write_bytecode = was
    problems = []
    for expected, commands in GUARD_CASES.items():
        for command in commands:
            verdict = guard.check(command)
            got = verdict[0] if verdict else None
            if got != expected:
                problems.append(f"{command!r}: expected {expected or 'nothing'}, got {got or 'nothing'}")
    return problems


# The CI's areas: each path, and the checks it must run (empty: docs, which run none). A path that misses an
# area it belongs to ships unchecked; one in an area it doesn't belong to wastes a run.
# Projects: the patterns in the generated pipeline (both providers); `code` is any change but docs.
PROJECT_AREAS = ("code", "python", "web", "images", "terraform")
EVERY = set(PROJECT_AREAS)
AREA_CASES: dict[str, set[str]] = {
    "README.md": set(),
    "CHANGELOG.md": set(),
    "AGENTS.md": set(),
    "docs/adr/0001-stack.md": set(),
    ".github/pull_request_template.md": set(),
    ".claude/agents/ui-dev.md": set(),
    "infra/terraform/aws/README.md": set(),
    "LICENSE": set(),
    "app/agents/answer/prompt.md": {"code", "python"},
    "app/api/main.py": {"code", "python"},
    "evals/recordings/0c01f4ca25ed4079.json": {"code", "python"},
    "evals/README.md": {"code", "python"},
    "config/models.yaml": {"code", "python"},
    ".claude/hooks/guard.py": {"code", "python"},
    "scripts/check_py_module_length.py": {"code", "python"},
    "pyproject.toml": {"code", "python", "images"},
    "uv.lock": {"code", "python", "images"},
    ".python-version": {"code", "python", "images"},
    "web/src/app/page.tsx": {"code", "web"},
    "web/README.md": {"code", "web"},
    "web/package-lock.json": {"code", "web", "images"},
    "web/Dockerfile": {"code", "web", "images"},
    ".nvmrc": {"code", "web", "images"},
    "scripts/npm_audit_gate.mjs": {"code", "web"},
    "docker/api.Dockerfile": {"code", "images"},
    "docker-compose.yml": {"code", "images"},
    "infra/terraform/aws/main.tf": {"code", "terraform"},
    "Makefile": EVERY,
    "make/backend.mk": EVERY,
    "security/audit-accepted.txt": EVERY,
    ".github/workflows/ci.yml": EVERY,
    "azure-pipelines.yml": EVERY,
    ".github/dependabot.yml": {"code"},
    ".vscode/settings.json": {"code"},
    ".claude/settings.json": {"code"},
    "docsite/index.md": {"code"},
    "README.md.orig": {"code"},
}
# This repo's own areas (.github/actions/changes). The renders' pack folders are also checked against
# init_project.py's choice of packs, in check_render_areas.
REPO_AREAS = ("selftest", "render-adk", "render-langgraph", "ruff", "workflows", "dependencies")
EVERY_REPO = set(REPO_AREAS)
RENDERS = {"selftest", "render-adk", "render-langgraph"}
REPO_AREA_CASES: dict[str, set[str]] = {
    "README.md": set(),
    "CHANGELOG.md": set(),
    "docs/validation.md": set(),
    ".github/pull_request_template.md": set(),
    ".github/ISSUE_TEMPLATE/bug_report.yml": set(),
    "NOTICE": set(),
    "init_project.py": RENDERS | {"ruff"},
    "selftest.py": {"selftest", "ruff"},
    "bench/day0.py": {"ruff"},
    "ruff.toml": {"ruff"},
    "base/CLAUDE.md": RENDERS,
    "packs/agents-common/files/app/agents/answer/prompt.md": RENDERS,
    "packs/agents-common/when-agents=adk/app/agents/runtime/__init__.py": {"selftest", "render-adk"},
    "packs/agents-common/when-agents=langgraph/app/agents/runtime/__init__.py": {"selftest", "render-langgraph"},
    "packs/frontend-nextjs/files/web/package.json": {"selftest", "render-adk", "dependencies"},
    "packs/backend-fastapi/files/pyproject.toml": RENDERS | {"dependencies"},
    "packs/docker/files/docker-compose.yml": {"selftest"},
    "packs/ci-azure/files/azure-pipelines.yml": {"selftest"},
    "packs/iac-terraform-gcp/files/infra/terraform/gcp/main.tf": {"selftest"},
    ".github/workflows/ci.yml": RENDERS | {"workflows", "dependencies"},
    ".github/workflows/lint.yml": {"ruff", "workflows", "dependencies"},
    ".github/workflows/security.yml": {"workflows", "dependencies"},
    ".github/actions/render/action.yml": {"render-adk", "render-langgraph", "workflows", "dependencies"},
    ".github/actions/changes/action.yml": EVERY_REPO,
    ".github/dependabot.yml": {"workflows"},
    ".github/CODEOWNERS": {"workflows"},
    "pyproject.toml": {"selftest", "dependencies"},
    "supreme_lead/__init__.py": {"selftest", "ruff"},
    "update.py": {"selftest", "ruff"},
    "plugin/skills/new/SKILL.md": {"selftest"},
    ".claude-plugin/marketplace.json": {"selftest"},
    ".github/workflows/release.yml": {"workflows", "dependencies"},
}


def _patterns(text: str) -> dict[str, re.Pattern[str]]:
    return {k: re.compile(v) for k, v in re.findall(r"^ +(DOCS|ALL|AREA_\w+): '(.+)'", text, re.M)}


def areas_of(patterns: dict[str, re.Pattern[str]], path: str, areas: tuple[str, ...]) -> set[str]:
    """The checks a change to `path` runs, as the CI's `changes` job decides."""
    if patterns["DOCS"].search(path):
        return set()
    every = "ALL" in patterns and patterns["ALL"].search(path)
    return {a for a in areas if a == "code" or every or patterns[f"AREA_{a.upper().replace('-', '_')}"].search(path)}


def check_areas(text: str, where: str, areas: tuple[str, ...], cases: dict[str, set[str]]) -> list[str]:
    """The pipeline's patterns send every case to the checks the table expects, and a move counts at both paths."""
    patterns = _patterns(text)
    if missing := [
        k for k in ("DOCS", *(f"AREA_{a.upper().replace('-', '_')}" for a in areas if a != "code")) if k not in patterns
    ]:
        return [f"{where} has no {', '.join(missing)}"]
    if "=$(git diff --no-renames --name-only " not in text:
        return [f"{where}: the diff needs --no-renames, or code moved into docs/ looks like a docs-only change"]
    return [
        f"{where}: {path} runs {sorted(got) or 'nothing'}, expected {sorted(want) or 'nothing'}"
        for path, want in cases.items()
        if (got := areas_of(patterns, path, areas)) != want
    ]


def _render_answers(flags: str) -> dict[str, str]:
    """A render's answers, as `init_project.py --yes` makes them from these flags."""
    words = flags.split()
    given = dict(zip(words[::2], words[1::2], strict=False))
    ans: dict[str, str] = {}
    for key, _, _, default in ip.QUESTIONS:
        ans[key] = given.get(f"--{key}", default) if ip.applicable(key, ans) else ("no" if key == "docker" else "none")
    for key, _, _, default in design.QUESTIONS:
        ans[key] = given.get(f"--{key}", default)
    return ans


def check_render_areas() -> list[str]:
    """Each CI render runs for a change to every pack folder it renders, and to no other."""
    ci = (ip.HERE / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    action = (ip.HERE / ".github" / "actions" / "render" / "action.yml").read_text(encoding="utf-8")
    patterns = _patterns((ip.HERE / ".github" / "actions" / "changes" / "action.yml").read_text(encoding="utf-8"))
    shared = " ".join(re.findall(r"(--\w[\w-]* \w+)", action.split("Render a project", 1)[1].split("setup-node", 1)[0]))
    renders = re.findall(r"^  (render-[\w-]+):\n(?:.*\n)*?.*flags: ([^,}]+)", ci, re.M)
    if not renders:
        return ["no render jobs found in .github/workflows/ci.yml"]
    problems = []
    for job, flags in renders:
        ans = _render_answers(f"{shared} {flags}")
        packs, flags_on = set(ip.packs_for(ans)), ip.flags_for(ans)
        for folder in sorted(p for p in (ip.HERE / "packs").glob("*/*") if p.is_dir()):
            pack, sub = folder.parent.name, folder.name
            want = pack in packs and (not sub.startswith("when-") or sub.removeprefix("when-") in flags_on)
            if bool(patterns[f"AREA_{job.upper().replace('-', '_')}"].search(f"packs/{pack}/{sub}/x")) != want:
                problems.append(f"{job} {'misses' if want else 'runs for'} packs/{pack}/{sub}/")
    return problems


def _jobs(pipeline: str, ci: str) -> list[tuple[str, str]]:
    """Each job's name and body in a GitHub workflow or an Azure pipeline."""
    head = r"^  ([\w-]+):$" if ci == "github" else r"^  - job: ([\w-]+)$"
    parts = re.split(head, pipeline.split("\njobs:\n", 1)[-1], flags=re.M)
    return list(zip(parts[1::2], parts[2::2], strict=True))


def check_pins() -> list[str]:
    """Every base image is pinned by digest (Scorecard's Pinned-Dependencies), and the uv image by UV_IMAGE_DIGEST."""
    problems = []
    for dockerfile in sorted((ip.HERE / "packs").rglob("*Dockerfile")):
        for line in dockerfile.read_text(encoding="utf-8").splitlines():
            if line.startswith("FROM ") and not line.startswith("FROM scratch") and "@sha256:" not in line:
                problems.append(f"{dockerfile.relative_to(ip.HERE)}: {line} has no digest")
            if line.startswith("FROM ghcr.io/astral-sh/uv:") and ip.UV_IMAGE_DIGEST not in line:
                problems.append(f"{dockerfile.relative_to(ip.HERE)}: the uv image isn't UV_IMAGE_DIGEST")
    return problems


def check_plugin() -> list[str]:
    """The marketplace lists the plugin, the plugin is the template's version, and its skill runs the
    packaged command, which pyproject.toml builds from TEMPLATE_VERSION."""
    marketplace = json.loads((ip.HERE / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
    problems = []
    for entry in marketplace["plugins"]:
        manifest = ip.HERE / entry["source"] / ".claude-plugin" / "plugin.json"
        if not manifest.exists():
            problems.append(f"marketplace.json: {entry['source']} has no .claude-plugin/plugin.json")
            continue
        plugin = json.loads(manifest.read_text(encoding="utf-8"))
        if plugin["name"] != entry["name"]:
            problems.append(f"marketplace.json names {entry['name']}, its plugin.json {plugin['name']}")
        if plugin.get("version") != ip.TEMPLATE_VERSION:
            problems.append(f"plugin.json is version {plugin.get('version')}, the template {ip.TEMPLATE_VERSION}")
    skill = (ip.HERE / "plugin" / "skills" / "new" / "SKILL.md").read_text(encoding="utf-8")
    if f"uvx --from {ip.TEMPLATE_SOURCE} supreme-lead" not in skill:
        problems.append("the new skill doesn't run the template from TEMPLATE_SOURCE")
    problems += [
        f"the new skill doesn't mention {s}" for s in ("--questions", "new --yes", "make check") if s not in skill
    ]
    project = tomllib.loads((ip.HERE / "pyproject.toml").read_text(encoding="utf-8"))
    if "supreme-lead" not in project["project"]["scripts"]:
        problems.append("pyproject.toml has no supreme-lead command")
    included = project["tool"]["hatch"]["build"]["targets"]["wheel"]["force-include"]
    problems += [
        f"pyproject.toml doesn't package {p}" for p in ("init_project.py", "base", "packs") if p not in included
    ]
    # `uv build`, as release.yml runs it, makes the wheel from the sdist: a source missing there stops the release.
    sdist = project["tool"]["hatch"]["build"]["targets"]["sdist"]["include"]
    problems += [f"pyproject.toml's sdist lacks {p}, which the wheel packages" for p in included if p not in sdist]
    return problems


def check_update(base: dict[str, str], tmp: str) -> list[str]:
    """`--update` brings in what the template changed, added and removed, and keeps the project's changes."""
    import contextlib  # noqa: PLC0415
    import io  # noqa: PLC0415
    import subprocess  # noqa: PLC0415

    import update  # noqa: PLC0415

    out = ip.generate({**base, "frontend": "none", "backend": "fastapi", "agents": "adk", "cloud": "none",
                       "iac": "none", "docker": "no", "ci": "none", "design": "none", "out": f"{tmp}/update"}, run_git=False)  # fmt: skip
    changed, added, removed = out / "docs/guidelines/day0.md", out / "docs/guidelines/versioning.md", out / "OLD.md"
    today, new = changed.read_text(encoding="utf-8"), added.read_text(encoding="utf-8")
    changed.write_text(today + "\nA line the old template had.\n", encoding="utf-8")  # a project from an older template
    added.unlink()
    removed.write_text("A file the old template made.\n", encoding="utf-8")
    identity = {
        "GIT_AUTHOR_NAME": "t",
        "GIT_AUTHOR_EMAIL": "t@t",
        "GIT_COMMITTER_NAME": "t",
        "GIT_COMMITTER_EMAIL": "t@t",
    }
    env = {**os.environ, **identity}
    for args in (["init", "-q", "-b", "main"], ["add", "-A"], ["commit", "-qm", "chore: project setup (selftest)"]):
        subprocess.run(["git", *args], cwd=out, env=env, check=True)  # noqa: S603, S607
    readme = out / "README.md"
    readme.write_text(readme.read_text(encoding="utf-8") + "\nOur own line.\n", encoding="utf-8")
    subprocess.run(["git", "commit", "-qam", "feat: ours"], cwd=out, env=env, check=True)  # noqa: S603, S607
    saved = {key: os.environ.get(key) for key in identity}
    os.environ.update(identity)  # update runs git with this process's environment
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            code = update.run(out)
    finally:
        for key, value in saved.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value
    problems = [] if code == 0 else [f"--update exited {code}"]
    branch = subprocess.run(
        ["git", "branch", "--show-current"], cwd=out, capture_output=True, text=True, check=True
    ).stdout.strip()  # noqa: S603, S607
    problems += [] if branch == f"chore/template-{ip.TEMPLATE_VERSION}" else [f"--update left the project on {branch}"]
    if changed.read_text(encoding="utf-8") != today:
        problems.append("--update didn't bring in a file the template changed")
    if not added.exists() or added.read_text(encoding="utf-8") != new:
        problems.append("--update didn't add a file the template added")
    if removed.exists():
        problems.append("--update kept a file the template removed")
    if "Our own line." not in readme.read_text(encoding="utf-8"):
        problems.append("--update lost the project's own change")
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
    problems += check_areas(pipeline, ip.CI_FILES[ci], PROJECT_AREAS, AREA_CASES)
    problems += [  # the commit subjects are checked on every PR, docs-only ones too
        f"{ip.CI_FILES[ci]}: the {job} job doesn't wait for `changes`, so a docs-only change runs it"
        for job, body in _jobs(pipeline, ci)
        if job not in {"changes", "commits"} and not re.search(r"^ +(needs|dependsOn): changes$", body, re.M)
    ]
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
                    "keep-branches,subagent-models,approve-commits,vendor-neutral,guard-destructive",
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
    guard = check_guard()
    failures += bool(guard)
    counts = ", ".join(f"{len(v)} {k or 'let through'}" for k, v in GUARD_CASES.items())
    print(
        f"[{'ok' if not guard else 'FAIL'}] destructive-command guard: {counts}{''.join(chr(10) + '      - ' + g for g in guard)}"
    )
    pins = check_pins()
    failures += bool(pins)
    print(
        f"[{'ok' if not pins else 'FAIL'}] base images pinned by digest{''.join(chr(10) + '      - ' + p for p in pins)}"
    )
    plugin = check_plugin()
    failures += bool(plugin)
    print(
        f"[{'ok' if not plugin else 'FAIL'}] the plugin and the packaged command{''.join(chr(10) + '      - ' + p for p in plugin)}"
    )
    repo = (
        check_areas(
            (ip.HERE / ".github" / "actions" / "changes" / "action.yml").read_text(encoding="utf-8"),
            ".github/actions/changes",
            REPO_AREAS,
            REPO_AREA_CASES,
        )
        + check_render_areas()
    )
    failures += bool(repo)
    print(
        f"[{'ok' if not repo else 'FAIL'}] CI areas: {len(AREA_CASES)} paths for projects (in each render), {len(REPO_AREA_CASES)} for this repo, and each render's pack folders{''.join(chr(10) + '      - ' + r for r in repo)}"
    )
    with tempfile.TemporaryDirectory() as tmp:
        upd = check_update(base, tmp) if shutil.which("git") else ["git isn't installed"]
        failures += bool(upd)
        print(
            f"[{'ok' if not upd else 'FAIL'}] --update: the template's changes in, the project's kept{''.join(chr(10) + '      - ' + u for u in upd)}"
        )
        for i, combo in enumerate(combos, 1):
            ans = {**base, **combo, "out": f"{tmp}/p{i}"}
            out = ip.generate(ans, run_git=False)
            problems = check_output(out, ip.packs_for(ans))
            print(f"[{'ok' if not problems else 'FAIL'}] combo {i}: {', '.join(ip.packs_for(ans)) or 'base only'}")
            for p in problems:
                print(f"      - {p}")
            failures += bool(problems)
    return 1 if failures else 0
