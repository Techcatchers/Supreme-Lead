# Day 0: the tooling comes first

The template already set up the following. **No feature code until everything below passes.**

| Concern | Setup |
|---|---|
| Rules and agent workflow | `AGENTS.md`, `CLAUDE.md`, `.claude/` (agents, rules, skills, settings) |
| Formatting and lint | @@IF backend@@ruff (Python)@@ENDIF_INLINE@@@@IF frontend@@ ESLint and Prettier (web)@@ENDIF_INLINE@@ |
| Types | @@IF backend@@pyright (strict on `app/`; Pylance reads the same config)@@ENDIF_INLINE@@@@IF frontend@@ TypeScript (`strict`)@@ENDIF_INLINE@@ |
| Architecture | @@IF backend@@import-linter contracts@@ENDIF_INLINE@@@@IF frontend@@ ESLint facade rules@@ENDIF_INLINE@@; a 400-line cap per file |
| Tests | @@IF backend@@pytest (anyio), coverage@@ENDIF_INLINE@@@@IF frontend@@ Vitest, Testing Library, Playwright with axe@@ENDIF_INLINE@@ |
| Git hooks | pre-commit (fast checks on commit, tests on push), gitleaks |
| Editor | `.vscode/`: the same tools and configs as the CLI |
| CI | `.github/workflows/ci.yml`, including the changelog check |
@@IF agents@@
| Evals | `evals/` and the `evals.yml` workflow |
@@ENDIF@@
@@IF iac@@
| Infrastructure | `infra/terraform/@@CLOUD@@` (`make tf-validate`) |
@@ENDIF@@

## Done means
- [ ] `make setup && make check` passes, and `pre-commit run --all-files` passes.
- [ ] VS Code shows **0 problems** on the skeleton.
- [ ] CI is green on the first PR.
@@IF agents@@
- [ ] A smoke eval writes its result (`evals/README.md`).
@@ENDIF@@
@@IF iac@@
- [ ] `make tf-validate` passes. Remote state is configured, and the plan has been reviewed (`docs/guidelines/infrastructure.md`).
@@ENDIF@@
- [ ] `CHANGELOG.md` records `0.1.0-dev.1`. Tag it only once the user approves.
