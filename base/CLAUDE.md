# @@PROJECT_NAME@@: Claude Code instructions

@AGENTS.md
@docs/HANDOFF.md

@@PROJECT_DESCRIPTION@@

- **Product facts:** `PRODUCT.md`.
@@IF frontend@@
- **Design system:** `DESIGN.md`.
@@ENDIF@@
- **Guidelines:** `docs/guidelines/`.
- **Decisions:** `docs/adr/`.

## How we work
1. **Cross-cutting change, or a new module, integration or schema:** the `architect` writes an ADR in `docs/adr/`.
@@IF ui@@
2. **Big UI change:** the `designer` makes an HTML artifact in `../@@PROJECT_SLUG@@-notes/design/`, outside the repo. Give the user its `file://` link first, then ask the design questions. **Stop for the user's approval.**
@@ENDIF@@
3. **Build:**
@@IF frontend@@
   - `ui-dev` works in `web/`.
@@ENDIF@@
@@IF backend@@
   - `backend-dev` works in `app/`@@IF agents@@, `evals/`@@ENDIF_INLINE@@.
@@ENDIF@@
   - They can run in parallel when the work is independent.
4. **Verify:** `qa-tester` writes and runs tests and reports defects.
5. **Review:** `code-reviewer` produces read-only, ranked findings. Fix every blocker.
6. **Hand over:** go through `docs/SELF_REVIEW.md` and send its handover message.
7. **The user approves.** Only then commit on the branch@@IF changelog@@, with `CHANGELOG.md` updated@@ENDIF_INLINE@@, push it and raise a PR to `main` (`docs/guidelines/versioning.md`). It's ready when @@IF ci@@its CI is green@@ENDIF_INLINE@@@@IF !ci@@`make check` passes (no CI yet)@@ENDIF_INLINE@@. **The user merges.**@@IF rule-tidy-after-merge@@ Then run `make tidy`.@@ENDIF_INLINE@@@@IF rule-approve-commits@@ Commits, tags and pushes always prompt.@@ENDIF_INLINE@@

Small changes can skip steps 1 and 2. Steps 6 and 7 are never skipped.

## Commands
`make setup` · `make check` · `make fmt` · `make lint` · `make typecheck` · `make test` · `make audit` · `make tidy`@@IF backend@@ · `make up` (local Postgres)@@ENDIF_INLINE@@@@IF agents@@ · `make eval`@@ENDIF_INLINE@@@@IF iac@@ · `make tf-validate` · `make tf-plan`@@ENDIF_INLINE@@

## Subagents and runs
- **Stop a stalled run early:** an agent, a test loop or a long job that spins, repeats the same failure, or makes calls with no new signal. Retry with a tighter scope.
- **Brief subagents with the rules that apply,** such as where artifacts go. Details: `docs/guidelines/claude-code-setup.md`.

## Gotchas
- **`main` is protected:** changes arrive only by PR.
@@IF frontend@@
@@IF docker@@
- **`make up` serves the main checkout's `web/`.** Switching branches there changes the running app under the user, which is why branch work goes in a worktree.
@@ENDIF@@
@@ENDIF@@
- **Deny-listed paths:** `.env` files and `~/.ssh`. Don't try to work around this.
@@IF ci=azure@@
- **Azure Pipelines builds a PR only through a build-validation policy on `main`.** Without one, queue the run on the branch (`az pipelines run --branch <branch>`) and watch that run.
@@ENDIF@@
@@IF ci=github@@
- **GitHub Actions runs on every PR.** Check it with `gh pr checks` before you say the PR is ready.
@@ENDIF@@
@@IF design@@
- **Impeccable hooks** run on every Edit or Write to a UI file, and again at the end of each turn. Treat their findings as review comments, and never use live mode.
@@ENDIF@@
@@IF iac@@
- **Never run `terraform apply` or `destroy` locally** without the user's approval. Infrastructure changes go through a reviewed plan (`docs/guidelines/infrastructure.md`).
@@ENDIF@@
