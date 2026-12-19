"""Working rules: the defaults a project starts with. Setup shows them so each can be kept,
reworded or switched off, and more added. AGENTS.md's "Working rules" lists the chosen ones and
the other docs point there, so each rule is written once.

To change a default for every new project: edit RULES, then add a CHANGELOG line."""

from __future__ import annotations

import json
import sys
from pathlib import Path

# (key, text). All on by default. {docker} is filled in for projects with Docker.
RULES: list[tuple[str, str]] = [
    (
        "approve-commits",
        "**Never commit, tag or push without the user's approval.** Propose the message and scope, then wait.",
    ),
    (
        "no-attribution",
        '**No AI attribution** in commits or PRs: no `Co-Authored-By`, "Generated with" line or session link.',
    ),
    ("merge-commits", "**PRs merge with a merge commit,** never squash or rebase."),
    ("keep-branches", "**Never delete a branch,** local or remote."),
    (
        "tidy-after-merge",
        "**Once a branch merges, run `make tidy`:** it removes merged worktrees{docker}. Branches stay.",
    ),
    ("tagged-stash", '**No bare `git stash`:** use `git stash push -m "<topic>"` or a WIP commit.'),
    ("check-commit", "**After committing, check `git log -1`** before you push: a hook can refuse a commit quietly."),
    (
        "subagent-models",
        "**Every subagent names its model:** `opus` at most, `sonnet` for routine work, never Fable or `inherit`.",
    ),
    (
        "vendor-neutral",
        "**Keep the code vendor-neutral:** no customer or third-party product names, real tenant URLs or real people's emails in code, "
        "tests, prompts or docs; use `example.com` hosts and made-up names. Your own product's branding is exempt. Names to catch go "
        "one per line in the untracked `.git/info/vendor-denylist`, which a pre-commit hook checks staged files against.",
    ),
    (
        "guard-destructive",
        "**Destructive commands ask first:** a hook asks the user before force pushes, hard resets, recursive deletes "
        "outside the project, `terraform destroy`, dropping a table or a volume, and deleting cloud resources, and "
        "refuses to delete `/` or `~`. Don't work around it.",
    ),
]
TIDY_DOCKER = " and this project's stale containers, images and build cache (named volumes stay)"

# What switching a rule off removes from .claude/settings.json.
PERMISSIONS: dict[str, tuple[str, list[str]]] = {
    "approve-commits": ("ask", ["Bash(git commit *)", "Bash(git tag *)", "Bash(git push *)"]),
    "keep-branches": (
        "deny",
        [
            "Bash(git push --delete *)",
            "Bash(git push * --delete *)",
            "Bash(git push * -d *)",
            "Bash(git push * :*)",
            "Bash(git branch -d *)",
            "Bash(git branch -D *)",
            "Bash(git branch --delete *)",
        ],
    ),
    "tagged-stash": ("deny", ["Bash(git stash)"]),
}

# What the template sets for a rule beyond its text. A reworded rule is the user's own, so these go
# with the old wording (and so does any doc line that tests the rule): said at the review.
ENFORCED = {
    "approve-commits": "Claude Code asks before git commit, tag and push",
    "keep-branches": "Claude Code is denied deleting a branch",
    "tagged-stash": "Claude Code is denied a bare git stash",
    "subagent-models": "make setup sets the design skill's subagents to opus",
    "vendor-neutral": "a pre-commit hook checks staged files against .git/info/vendor-denylist",
    "guard-destructive": "a Claude Code hook (.claude/hooks/guard.py) asks before destructive commands",
}
GUARD = ".claude/hooks/guard.py"


def defaults(docker: bool) -> list[tuple[str, str]]:
    return [(key, text.replace("{docker}", TIDY_DOCKER if docker else "")) for key, text in RULES]


def from_flags(off: str | None, reworded: list[str], added: list[str], docker: bool) -> list[tuple[str, str]]:
    """--rules-off KEY,KEY  --rule-text KEY=TEXT  --rule TEXT"""
    keys = {key for key, _ in RULES}
    off_keys = {k.strip() for k in (off or "").split(",") if k.strip()}
    texts = dict(item.split("=", 1) for item in reworded if "=" in item)
    if bad := (off_keys | set(texts)) - keys or [item for item in reworded if "=" not in item]:
        sys.exit(f"unknown rule {sorted(bad)}; the keys are {', '.join(sorted(keys))} (--rule-text takes KEY=TEXT)")
    chosen = [
        (f"{key}-reworded", texts[key]) if key in texts else (key, text)
        for key, text in defaults(docker)
        if key not in off_keys
    ]
    for key in sorted(set(texts) & set(ENFORCED) - off_keys):
        print(f"Reworded {key}: it's your own rule now, so this goes with the old wording: {ENFORCED[key]}.")
    return chosen + [(f"custom-{i}", text) for i, text in enumerate(added, 1)]


def _plain(text: str) -> str:
    return text.replace("**", "").replace("`", "")


def review(rules: list[tuple[str, str]]) -> list[tuple[str, str]]:
    """Show the defaults; switch, reword or add until the user accepts."""
    rows = [[key, text, True] for key, text in rules]
    while True:
        print("\nWorking rules. They go into AGENTS.md, where you can change them later too:")
        for i, (_, text, on) in enumerate(rows, 1):
            print(f"  {i:>2}) [{'on ' if on else 'off'}] {_plain(text)}")
        raw = input(
            'A number switches a rule off or on, "e 3" rewords rule 3, "a" adds one, Enter keeps them: '
        ).strip()
        if not raw:
            return [(key, text) for key, text, on in rows if on]
        if raw.isdigit() and 1 <= int(raw) <= len(rows):
            rows[int(raw) - 1][2] = not rows[int(raw) - 1][2]
        elif raw.startswith("e ") and raw[2:].strip().isdigit() and 1 <= int(raw[2:]) <= len(rows):
            row = rows[int(raw[2:]) - 1]
            if new := input(f"New wording (Enter keeps it):\n  {_plain(str(row[1]))}\n> ").strip():
                key = str(row[0]).removesuffix("-reworded")
                row[0], row[1] = f"{key}-reworded", new
                if key in ENFORCED:
                    print(
                        f"  Reworded, it's your own rule, so this goes with the old wording: {ENFORCED[key]}. Set it again in .claude/settings.json if you want it."
                    )
        elif raw == "a" and (text := input("The new rule: ").strip()):
            rows.append([f"custom-{sum(k.startswith('custom-') for k, *_ in rows) + 1}", text, True])
        else:
            print(f"  '{raw}' isn't one of those.")


def chosen(ans: dict[str, str]) -> list[tuple[str, str]]:
    return [tuple(r) for r in json.loads(ans["rules"])] if "rules" in ans else defaults(ans.get("docker") == "yes")


def switched_off(ans: dict[str, str]) -> list[str]:
    """The template's rules the project has neither kept nor reworded."""
    have = {key.removesuffix("-reworded") for key, _ in chosen(ans)}
    return [key for key, _ in RULES if key not in have]


def markdown(rules: list[tuple[str, str]]) -> str:
    return "\n".join(f"- {text}" for _, text in rules) or "- None chosen at setup."


def enforce(out: Path, keys: set[str]) -> None:
    """Drop the permissions and the hook of the rules switched off."""
    path = out / ".claude" / "settings.json"
    settings = json.loads(path.read_text(encoding="utf-8"))
    for key, (kind, patterns) in PERMISSIONS.items():
        if key not in keys:
            settings["permissions"][kind] = [p for p in settings["permissions"][kind] if p not in patterns]
    if "guard-destructive" not in keys:
        hooks = settings.get("hooks", {})
        kept = [m for m in hooks.get("PreToolUse", []) if not any(GUARD in h["command"] for h in m["hooks"])]
        if kept:
            hooks["PreToolUse"] = kept
        else:
            hooks.pop("PreToolUse", None)
        (out / GUARD).unlink(missing_ok=True)
        hooks_dir = out / ".claude" / "hooks"
        if hooks_dir.is_dir() and not any(hooks_dir.iterdir()):
            hooks_dir.rmdir()
    path.write_text(json.dumps(settings, indent=2) + "\n", encoding="utf-8")
