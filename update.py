"""`init_project.py --update <project>`: bring a project made from the template up to today's template,
as a branch to review (ADR 0001, D11).

The project's answers are in its `.template.json`. They're rendered again with today's template and
committed onto a `template` branch in the project, whose first commit is the project's own setup
commit: the template's output before anyone changed it. Then `template` is merged into a new
`chore/template-<version>` branch. Git's three-way merge does the rest: what the template changed
comes in, what the project changed stays, and a file both changed is a conflict to resolve, never
an overwrite. Nothing touches `main`; push the branch and review it as a PR.

What `make setup` adds (the lockfiles, the skills copied into the project) isn't rendered, so the
`template` branch keeps it from the setup commit: run `make setup` on the branch to bring it up to date.
"""

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import design
import init_project as ip
import rules

ARTIFACTS = ("uv.lock", "web/package-lock.json", "skills-lock.json", ".claude/skills/")
SETUP_SUBJECT = "chore: project setup ("


def _git(project: Path, *args: str, env: dict[str, str] | None = None, check: bool = True) -> str:
    run = subprocess.run(["git", *args], cwd=project, capture_output=True, text=True, env=env, check=False)  # noqa: S603, S607
    if check and run.returncode:
        sys.exit(f"git {' '.join(args)} failed in {project}:\n{run.stderr.strip()}")
    return run.stdout.strip()


def answers(meta: dict) -> tuple[dict[str, str], list[str]]:
    """The project's answers for today's template, and what changed in them on the way.

    A question added since takes its default. A rule kept as worded takes today's wording, a reworded
    or added one stays as the project has it, and a rule the template has added since joins, unless
    the project switched it off at setup. A project made before `.template.json` recorded the rules
    switched off doesn't get new rules: it can't tell them from ones it switched off."""
    ans, notes = dict(meta["answers"]), []
    for key, _, _, default in ip.QUESTIONS:
        if key not in ans:
            ans[key] = default if ip.applicable(key, ans) else ("no" if key == "docker" else "none")
            notes.append(f"New question {key}: took its default, {ans[key]}.")
    for key, _, _, default in design.QUESTIONS:
        ans.setdefault(key, default)
    today = dict(rules.defaults(ans.get("docker") == "yes"))
    recorded = [tuple(rule) for rule in ans.get("rules", [])]
    as_worded = {key for key, _ in recorded if not key.endswith("-reworded") and not key.startswith("custom-")}
    gone = sorted(as_worded - today.keys())
    kept = [
        (key, today.get(key, text)) if key in as_worded else (key, text) for key, text in recorded if key not in gone
    ]
    notes += [f"Rule {key} is no longer in the template: it goes." for key in gone]
    have = {key.removesuffix("-reworded") for key, _ in kept}
    if "rules_off" in ans:
        new = [key for key in today if key not in have and key not in ans["rules_off"]]
        kept += [(key, today[key]) for key in new]
        notes += [f"New rule {key}: added (switch it off with --rules-off when you render again)." for key in new]
    elif missing := [key for key in today if key not in have]:
        notes.append(
            f"Not added: {', '.join(missing)}. Each is new in the template or was switched off at setup, "
            "and this project's .template.json can't say which. Add one to AGENTS.md by hand if you want it."
        )
    ans["rules"] = json.dumps(kept)
    return ans, notes


def _base(project: Path, given: str | None) -> str:
    """The commit the template's output was last committed in: the `template` branch, else the setup commit."""
    if given:
        return _git(project, "rev-parse", "--verify", f"{given}^{{commit}}")
    if _git(project, "rev-parse", "--verify", "-q", "refs/heads/template", check=False):
        return _git(project, "rev-parse", "refs/heads/template")
    added = _git(project, "log", "--diff-filter=A", "--format=%H %s", "--", ".template.json").splitlines()
    if not added or not added[-1].split(" ", 1)[-1].startswith(SETUP_SUBJECT):
        sys.exit(
            "The commit that added .template.json isn't the template's own setup commit, so it may hold "
            "changes of yours. Pass --base <commit>: the commit whose files are the template's output, unchanged."
        )
    return added[-1].split(" ", 1)[0]


def _render(meta: dict, ans: dict[str, str], into: Path) -> None:
    ip.generate({**ans, "out": str(into)}, run_git=False)
    if "skills" in meta:  # setup adds it beside the render
        fresh = json.loads((into / ".template.json").read_text(encoding="utf-8"))
        fresh["skills"] = meta["skills"]
        (into / ".template.json").write_text(json.dumps(fresh, indent=2) + "\n", encoding="utf-8")


def run(project: Path, given_base: str | None = None) -> int:
    project = project.expanduser().resolve()
    meta = json.loads((project / ".template.json").read_text(encoding="utf-8"))
    if _git(project, "status", "--porcelain"):
        sys.exit(f"{project} has uncommitted changes: commit or stash them first.")
    branch = f"chore/template-{ip.TEMPLATE_VERSION}"
    if _git(project, "rev-parse", "--verify", "-q", f"refs/heads/{branch}", check=False):
        sys.exit(f"{branch} already exists: review and merge it, or rename it to update again.")
    base = _base(project, given_base)
    ans, notes = answers(meta)
    with tempfile.TemporaryDirectory() as tmp:
        render = Path(tmp) / "render"
        _render(meta, ans, render)
        for path in _git(project, "ls-tree", "-r", "--name-only", base).splitlines():
            if path.startswith(ARTIFACTS):  # setup's, not the render's: kept as they were
                kept = render / path
                kept.parent.mkdir(parents=True, exist_ok=True)
                kept.write_bytes(
                    subprocess.run(
                        ["git", "show", f"{base}:{path}"], cwd=project, capture_output=True, check=True
                    ).stdout
                )  # noqa: S603, S607
        index = {**os.environ, "GIT_INDEX_FILE": str(Path(tmp) / "index")}
        _git(project, "--work-tree", str(render), "add", "-A", env=index)
        tree = _git(project, "write-tree", env=index)
    # .template.json's `generated` time differs on every render: it alone isn't an update.
    if not _git(project, "diff", "--name-only", base, tree, "--", ".", ":(exclude).template.json"):
        print(f"{project.name} already has template v{ip.TEMPLATE_VERSION}'s output: nothing to update.")
        return 0
    old = meta.get("template_version", "?")
    commit = _git(
        project, "commit-tree", tree, "-p", base, "-m", f"chore: template v{ip.TEMPLATE_VERSION}, from v{old}"
    )
    _git(project, "update-ref", "refs/heads/template", commit)
    changed = _git(project, "diff", "--stat", base, commit)
    _git(project, "switch", "-q", "-c", branch)
    message = f"chore: template v{ip.TEMPLATE_VERSION}, from v{old}\n\n" + "\n".join(notes)
    merged = subprocess.run(
        ["git", "merge", "--no-ff", "-m", message, "template"], cwd=project, capture_output=True, text=True, check=False
    )  # noqa: S603, S607
    print(f"Template v{old} → v{ip.TEMPLATE_VERSION}, on branch {branch}. What the template changed:\n{changed}")
    for note in notes:
        print(f"  - {note}")
    if merged.returncode:
        conflicts = _git(project, "diff", "--name-only", "--diff-filter=U", check=False)
        print(
            f"\nThe project and the template both changed these; resolve each, `git add` it, then `git commit`:\n{conflicts}"
            if conflicts
            else f"\nThe merge stopped:\n{merged.stdout}{merged.stderr}"
        )
    print(
        "\nNext: `make setup` (it refreshes the lockfiles: commit them), `make check`, then push the branch and open a PR."
    )
    return 1 if merged.returncode else 0
