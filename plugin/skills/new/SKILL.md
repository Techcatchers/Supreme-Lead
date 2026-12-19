---
name: new
description: Start a new project from the Supreme Lead template, an AI-agent app (FastAPI with Google ADK or LangGraph, and optionally Next.js, Docker, Terraform and CI) with its tests, hooks, evals and Claude Code setup, green on day 0. Use when the user asks to start, create, scaffold or bootstrap a project with Supreme Lead.
argument-hint: "[project name]"
---

# Start a new project with Supreme Lead

The generator is a command: `SL="uvx --from git+https://github.com/Techcatchers/Supreme-Lead supreme-lead"` (an organization's fork puts its own URL here, as `TEMPLATE_SOURCE` in `init_project.py`). In a clone of the template (`init_project.py` in the working directory), use `python3 init_project.py` instead, with the same flags.

**It needs:** uv, and git with `user.name` and `user.email` set (the first commit needs them). A frontend, and the project's skills, need Node 26 (`npx`); Terraform needs Terraform. Check what's missing before you start, and say how to install it.

1. **Get the questions:** `$SL --questions` prints every question with its options and default, the working rules and the flags, as JSON. Don't guess them: they change with the template.
2. **Ask the user** with AskUserQuestion, up to four questions per call, the name first. Put each question's default first and mark it "(Recommended)". A free-text answer, such as the name or the accent colour, comes through "Other". Skip a question whose `asked_only_when` doesn't hold, and pass no flag for it. The UI-style questions only matter with a frontend. If the user gave the name as this skill's argument, don't ask for it again.
3. **Show the working rules as the defaults.** For each, the user keeps it, switches it off (`--rules-off KEY,KEY`), rewords it (`--rule-text KEY=TEXT`), or adds one of their own (`--rule TEXT`). Rewording a rule makes it theirs, and what the template set for it goes with the old wording: say what (the rule's `also_sets`) before you run anything.
4. **Make it:** `$SL new --yes --name "<name>" <flags>`. It writes `~/<slug>` (or `--out <dir>`), runs `make setup` and makes the first commit. `--no-setup` skips the setup; `--git init` makes the repo without a commit, `--git none` no repo.
5. **Check it** in the new directory: `make check`, then `make audit` (after `--no-setup`, run `make setup` first). Report each result as it is; if one fails, show its output rather than calling the project ready.
**To update a project made from the template** instead, run `$SL --update <project>`: it merges today's template into the project on a `chore/template-<version>` branch. Report what it printed (the template's changes, any conflicts and the next steps) and don't merge the branch yourself.

6. **Hand over:** tell the user to open Claude Code in the new directory, where the project's own `CLAUDE.md`, `AGENTS.md`, subagents and rules take over. Don't keep working on the new project from this session.
