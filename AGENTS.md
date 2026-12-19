# AGENTS.md: project-template

This repo generates new projects: the same Day-0 setup every time, kept current here. You'll do one of two jobs in it.

## Start a new project for the user
1. **Get the questions:** `python3 init_project.py --questions` prints every question with its options and default, the working rules and the flags, as JSON. Don't read the scripts for them.
2. **Ask the user**, the name first, defaults marked. Skip a question whose `asked_only_when` doesn't hold, and pass no flag for it: setup fills it in. The UI-style questions only matter with a frontend.
3. **Show the working rules as the defaults.** For each, the user keeps it, switches it off (`--rules-off KEY,KEY`), rewords it (`--rule-text KEY=TEXT`), or adds their own (`--rule TEXT`). Rewording a rule makes it theirs, and what the template set for it goes with the old wording: tell them what before you run setup (each rule's `also_sets`). Their wording is used as typed, Markdown included.
4. **Create it:** `python3 init_project.py --yes --name "<name>" <flags>`. It writes `~/<slug>` (or `--out <dir>`), runs `make setup` (`--no-setup` skips it) and makes the first commit: `--git init` makes the repo with no commit, `--git none` no repo.
5. **Check it** in the new directory, `make check` and `make audit` (after `--no-setup`, run `make setup` first). Then tell the user to open Claude Code there, where its own `CLAUDE.md`, `AGENTS.md`, subagents and rules take over.

## Change the template
- **Layout:**
  - `base/`: every project;
  - `packs/<pack>/`: `files/`, `fragments/`, and `when-<flag>/` for files only some projects get;
  - `init_project.py`: generation;
  - `ask.py`: the questions;
  - `rules.py`: the working rules;
  - `design.py`: the design tokens;
  - `selftest.py`: the checks.

  Root files, `docs/` included, are never copied into a project.
- **The packaged command** (`pyproject.toml`, `supreme_lead/`): `uvx --from git+https://github.com/Techcatchers/Supreme-Lead supreme-lead new` runs `init_project.py` from a wheel that holds it, the scripts beside it, `base/` and `packs/`. A new script the generator imports goes in `pyproject.toml`'s `force-include` too. CI checks that the wheel makes the same project as the clone.
- **The Claude Code plugin** (`.claude-plugin/marketplace.json`, `plugin/`): its `/supreme-lead:new` skill runs the packaged command, with the same steps as "Start a new project" above. Change both together. Check it with `claude plugin validate .`.
- **Markers:** `@@IF flag@@` … `@@ENDIF@@` around lines, `@@IF flag@@…@@ENDIF_INLINE@@` within a line, and `@@TOKEN@@`. The flags are each answer (`agents`, `agents=adk`, `ci=github`), `ui`, and `rule-<key>` for each working rule kept as worded.
- **A working rule** is written once, in `rules.py`'s `RULES`: it becomes the project's `AGENTS.md` list. Other docs point there, or test `rule-<key>`.
- **After any change:**
  1. Run `python3 init_project.py --selftest`.
  2. Render one real project and run `make check` and `make audit` in it.
  3. Add a `CHANGELOG.md` entry under Unreleased.
  4. A decision that spans packs gets an ADR in `docs/adr/`.
  5. Run `uvx ruff@0.17.8 format .` and `uvx ruff@0.17.8 check .` (`ruff.toml`: the scripts beside `init_project.py`).

  CI (`.github/workflows/ci.yml`) runs steps 1 and 2 on every PR: the selftest, then an ADK project with Next.js and a LangGraph API project, each through `make setup`, `make check` and `make audit`. `lint.yml` runs step 5 and lints the workflows, and `security.yml` runs CodeQL, dependency review and gitleaks. All are required before a PR merges into `main`. A docs-only PR (docs/, root and `.github/` Markdown, the issue forms, LICENSE, NOTICE; never `base/` or `packs/`) skips all but CodeQL and gitleaks, at job level, so the required checks still pass (`.github/actions/changes`).
- **Git:** work on `feature/*` or `bugfix/*` in a worktree, and ask before committing. Merges into `main` use a merge commit.
