# Contributing

Thanks for helping. The template's promise is that what it generates is green on day 0, so every change keeps that true.

**Start with a fork** ([fork it](https://github.com/Techcatchers/Supreme-Lead/fork)), clone it, and send PRs from a branch in it. The same fork can carry your organization's own standards: the README's [Make it your organization's](README.md#make-it-your-organizations) says how, and what's useful beyond your organization is welcome back here.

## How the repo is laid out

`base/` goes into every project; `packs/<pack>/` holds `files/`, `fragments/` and `when-<flag>/` for files only some projects get. `init_project.py` renders them, `ask.py` asks the questions, `rules.py` holds the working rules, `design.py` the design tokens and `selftest.py` the checks. The README's [Reference](README.md#reference) ("How it's built") has the markup and the packs, and [`AGENTS.md`](AGENTS.md) the same for a coding agent. Root files, `docs/` included, never go into a project.

## Every change

1. Work on a `feature/*` or `bugfix/*` branch.
2. Run `python3 init_project.py --selftest`.
3. Render a real project the change touches, then run `make setup`, `make check` and `make audit` in it:

   ```sh
   python3 init_project.py --name demo --yes --out /tmp/demo --no-setup --git init <flags>
   cd /tmp/demo && make setup && make check && make audit
   ```

   A Python file you change in a pack is formatted in the render (`make fmt-py`); copy it back unless it holds `@@` markup.
4. An agent change ships with its eval: record it on a model you can share (`make eval LIVE=1`, a local Ollama model is fine), read the recordings, and commit them in the pack.
5. Add a `CHANGELOG.md` entry under Unreleased.
6. A decision that spans packs gets an ADR in `docs/adr/`.
7. Run `uvx ruff@0.17.8 format .` and `uvx ruff@0.17.8 check .` for the scripts beside `init_project.py` (`ruff.toml`; `packs/` and `base/` are checked through their renders).
8. Raise a PR. `main` takes changes only by PR, and these checks must pass first:
   - **ci:** the selftest, then an ADK project with Next.js and a LangGraph API project through steps 3 and 4's checks;
   - **lint:** ruff (lint and format), actionlint and zizmor on the workflows;
   - **security:** CodeQL on the Python and the workflows, dependency review, and gitleaks on every commit.

   A docs-only PR (`docs/`, Markdown at the root or directly in `.github/`, the issue forms, `LICENSE` and `NOTICE`; never `base/` or `packs/`) skips everything except CodeQL and gitleaks. The skipped jobs report success, so it can still merge.

   A maintainer's review is needed too, and open conversations must be resolved. PRs merge with a merge commit, and a branch that's behind `main` is updated first.

## Adding a pack

1. Create `packs/<area>-<name>/` with `files/`, and optionally `when-<flag>/` and `fragments/`.
2. Add the option to `QUESTIONS` and the pack to `packs_for`, both in `init_project.py`.
3. Meet the same bar as the others:
   - a formatter, a linter, a type checker and tests;
   - the 400-line cap;
   - facades;
   - a pre-commit hook, and a CI job for each provider (`fragments/ci-github.yaml` and `ci-azure.yaml`) that waits for `changes`, so a docs-only change skips it (the selftest checks);
   - VS Code settings;
   - a `.claude/rules/` file and a `docs/guidelines/` page;
   - `make/<pack>.mk`.

   No project skills.
4. Add a combination to `run()` in `selftest.py`, run `--selftest`, then render a real project and run `make check` (and `make tf-validate` where it applies).
5. Add a CHANGELOG entry.

## What never goes in

- Anything from your employer, a client or a real project: names, people, addresses, internal project names, cloud project, account or organization IDs.
- Secrets, keys or `.env` files.
- Run outputs, screenshots and mocks.
- Versions that aren't pinned.

## Licence

Contributions are under the repo's licence, Apache-2.0 (`LICENSE`).
