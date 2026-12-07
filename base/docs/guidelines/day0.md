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
@@IF ci=github@@
| CI | `.github/workflows/ci.yml` (GitHub Actions), including the changelog check |
@@ENDIF@@
@@IF ci=azure@@
| CI | `azure-pipelines.yml` (Azure Pipelines), including the changelog check |
@@ENDIF@@
@@IF !ci@@
| CI | None yet: `make check` and the git hooks are the gate until one is set up |
@@ENDIF@@
@@IF agents@@
| Evals | `evals/`: `make eval` on recorded replies, in `make check` and CI |
@@ENDIF@@
@@IF iac@@
| Infrastructure | `infra/terraform/@@CLOUD@@` (`make tf-validate`) |
@@ENDIF@@

## Keeping it green
- **The lockfiles are the pins.** Commit them with the change that moves them.
- **Never bypass the hooks** with `--no-verify`.@@IF ci@@ CI runs the same checks, so a bypass only moves the failure.@@ENDIF_INLINE@@
- **Bump hook revisions** only with `pre-commit autoupdate`, in a dedicated PR.
- **Secrets:** `.env.example` documents every variable. A real `.env` is never committed, and gitleaks blocks it.
@@IF ci@@

## CI
- **Pinned:**
@@IF backend@@
  - uv, `@@UV_VERSION@@`@@IF docker@@, the same as in `docker/api.Dockerfile`: bump both together@@ENDIF_INLINE@@;
@@ENDIF@@
@@IF frontend@@
  - Node, read from `.nvmrc`;
@@ENDIF@@
@@IF ci=azure@@
@@IF iac@@
  - Terraform, in its job;
@@ENDIF@@
@@ENDIF@@
  - everything else, by the lockfiles.
@@IF backend@@
- **The uv cache:** the python job restores uv's download cache, keyed on `uv.lock`, so a run downloads nothing while the lock is unchanged.@@IF docker@@ The image build starts from the same cache (`make images UV_SEED=<dir>`).@@ENDIF_INLINE@@
@@ENDIF@@
@@IF ci=azure@@
- **Shortcuts:** a change that touches only `docs/` or `.md` files runs only the CHANGELOG check, and images build only when a Dockerfile, the Makefile or a dependency file changes. `main` always runs every job.
- **Protect `main`** (Azure Repos, branch policies): a minimum number of reviewers, and a build-validation policy that runs `azure-pipelines.yml`. Changes then arrive only by PR.
- **Without that policy, a PR runs no CI.** Azure Repos ignores the `pr:` trigger, so queue the branch by hand (`az pipelines run --name <pipeline> --branch <branch>`) and watch that run.
@@ENDIF@@
@@IF ci=github@@
- **Protect `main`** (repository settings, branch rules): require a pull request, the `ci` checks and one review, and block force pushes.
@@ENDIF@@
- **A local run doesn't stand in for CI.** A Mac can pass what the Linux runner fails. A PR is ready only once its CI run is green; after a merge, check `main`'s run (`docs/guidelines/versioning.md`).
@@ENDIF@@

## Done means
- [ ] `make setup && make check` passes, and `pre-commit run --all-files` passes.
- [ ] VS Code shows **0 problems** on the skeleton.
@@IF ci@@
- [ ] @@IF ci@@CI is green on the first PR, and @@ENDIF_INLINE@@`main` is protected.
@@ENDIF@@
@@IF docker@@
- [ ] `make up` brings the stack up@@IF backend@@, and `/api/health` returns ok@@ENDIF_INLINE@@.
@@ENDIF@@
@@IF agents@@
- [ ] The example agent's eval writes its result (`evals/README.md`).
@@ENDIF@@
@@IF iac@@
- [ ] `make tf-validate` passes. Remote state is configured, and the plan has been reviewed (`docs/guidelines/infrastructure.md`).
@@ENDIF@@
- [ ] `CHANGELOG.md` records `0.1.0-dev.1`. Tag it only once the user approves.
