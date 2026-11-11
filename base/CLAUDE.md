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
@@IF frontend@@
2. **Big UI change:** the `designer` makes an HTML artifact in `docs/design/`. **Stop for the user's approval.**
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
7. **The user approves.** Only then commit, using Conventional Commits, and update `CHANGELOG.md`. Commits, tags and pushes always prompt.

Small changes can skip steps 1 and 2. Steps 6 and 7 are never skipped.

## Commands
`make setup` · `make check` · `make fmt` · `make lint` · `make typecheck` · `make test`@@IF backend@@ · `make up` (local Postgres)@@ENDIF_INLINE@@@@IF agents@@ · `make eval`@@ENDIF_INLINE@@@@IF iac@@ · `make tf-validate` · `make tf-plan`@@ENDIF_INLINE@@

## Gotchas
- **Deny-listed paths:** `.env` files and `~/.ssh`. Don't try to work around this.
@@IF design@@
- **Impeccable hooks** run on every Edit or Write to a UI file. Treat their findings as review comments, and never use live mode.
@@ENDIF@@
@@IF iac@@
- **Never run `terraform apply` or `destroy` locally** without the user's approval. Infrastructure changes go through a reviewed plan (`docs/guidelines/infrastructure.md`).
@@ENDIF@@
