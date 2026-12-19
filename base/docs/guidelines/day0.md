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
| CI | `.github/workflows/ci.yml` (GitHub Actions), including the @@IF changelog@@changelog@@ENDIF_INLINE@@@@IF !changelog@@commit-message@@ENDIF_INLINE@@ check |
@@ENDIF@@
@@IF ci=azure@@
| CI | `azure-pipelines.yml` (Azure Pipelines), including the @@IF changelog@@changelog@@ENDIF_INLINE@@@@IF !changelog@@commit-message@@ENDIF_INLINE@@ check |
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
- **Take the template's improvements** with `uvx --from git+https://github.com/Techcatchers/Supreme-Lead supreme-lead --update .`: it merges today's template into this project on a `chore/template-<version>` branch, for review as a PR. Your changes stay, and a file you and the template both changed is a conflict to resolve, never overwritten. Then `make setup` (it refreshes the lockfiles) and `make check`.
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
- **Each job runs only for its own area:** the pipeline's `changes` job sorts the changed files by its `AREA_` patterns, and a job whose area didn't change is skipped. A skip counts as passing, so a required check still passes; never skip a job with a trigger path filter instead, which leaves its check unreported and blocks the merge.
  - **Docs** are in no area: `docs/`, Markdown at the root or in `.github/`, `.claude/` or `infra/`, `LICENSE` and `NOTICE`. Markdown anywhere else is code@@IF agents@@ (`app/`'s prompts are Markdown)@@ENDIF_INLINE@@.@@IF !changelog@@ The commit subjects are checked on every PR.@@ENDIF_INLINE@@
@@IF backend@@
  - **python:** Python files, `app/`, `tests/`@@IF agents@@, `evals/`, `config/`@@ENDIF_INLINE@@, `pyproject.toml`, `uv.lock` and `.python-version`.
@@ENDIF@@
@@IF frontend@@
  - **web:** `web/`, `.nvmrc` and the `.mjs` scripts.
@@ENDIF@@
@@IF docker@@
  - **images:** the Dockerfiles, `docker/`, `.dockerignore`, `docker-compose.yml`, the dependency files and the runtime pins. App code alone doesn't rebuild the image: the tests check it, and the scan reads only packages.
@@ENDIF@@
@@IF iac@@
  - **terraform:** `infra/`.
@@ENDIF@@
  - **Every job** runs for a change to the CI, the Makefile or `security/`, for any doubt, and once a week, so the audits@@IF docker@@ and the image scan@@ENDIF_INLINE@@ see new advisories in code no one changed.
@@IF ci=azure@@
- **On Azure,** a PR compares with its target branch and `main` with the pipeline's last green run, so a batched run covers every merge since.
- **Protect `main`** (Azure Repos, branch policies): a minimum number of reviewers, and a build-validation policy that runs `azure-pipelines.yml`. Changes then arrive only by PR.
- **Dependency updates:** `renovate.json` configures Renovate. On Azure DevOps it runs from a pipeline you add once, with a token that can open PRs (Renovate's Azure DevOps docs); its PRs then run CI like any other. The uv image is left to you: bump it with `UV_VERSION`.
- **Without that policy, a PR runs no CI.** Azure Repos ignores the `pr:` trigger, so queue the branch by hand (`az pipelines run --name <pipeline> --branch <branch>`) and watch that run.
@@ENDIF@@
@@IF ci=github@@
- **Protect `main`** (repository settings, branch rules): require a pull request, the `ci` checks and one review, and block force pushes.
- **Dependency updates:** Dependabot (`.github/dependabot.yml`) opens weekly PRs, minor and patch grouped; they run CI like any other.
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
- [ ] `make up` brings the stack up@@IF backend@@, and `/api/health` returns ok@@ENDIF_INLINE@@@@IF agents@@; with `OTEL_EXPORTER_OTLP_ENDPOINT` uncommented in `.env`, `make eval` shows its runs in Phoenix at http://localhost:6006@@ENDIF_INLINE@@.
@@ENDIF@@
@@IF agents@@
- [ ] The example agent's eval writes its result (`evals/README.md`).
@@ENDIF@@
@@IF iac@@
- [ ] `make tf-validate` passes. Remote state is configured, and the plan has been reviewed (`docs/guidelines/infrastructure.md`).
@@ENDIF@@
@@IF changelog@@
- [ ] `CHANGELOG.md` records `0.1.0-dev.1`. Tag it only once the user approves.
@@ENDIF@@
@@IF !changelog@@
- [ ] `0.1.0-dev.1` is an annotated tag, made once the user approves.
@@ENDIF@@
