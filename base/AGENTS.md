# AGENTS.md: rules for coding agents and people

@@PROJECT_NAME@@'s guidelines live in `docs/guidelines/`. When a guideline and this file disagree, the guideline wins.

## Read before changing code
| Area | Read |
|---|---|
@@IF frontend@@
| Frontend (`web/`) | `docs/guidelines/frontend.md` |
@@ENDIF@@
@@IF backend@@
| Backend (`app/`) | `docs/guidelines/backend.md` |
@@ENDIF@@
@@IF agents@@
| Agents, prompts and models | `docs/guidelines/agent-engineering.md` |
@@ENDIF@@
@@IF iac@@
| Infrastructure (`infra/`) | `docs/guidelines/infrastructure.md` |
@@ENDIF@@
| Logging and debugging | `docs/guidelines/logging-and-debugging.md` |
| Product facts and design system | `PRODUCT.md`@@IF ui@@ · `DESIGN.md`@@ENDIF_INLINE@@ |
| Claude setup, subagents, workflow, commits | `docs/guidelines/claude-code-setup.md` |
| Versioning@@IF changelog@@ and changelog@@ENDIF_INLINE@@ | `docs/guidelines/versioning.md` |
| **Before handing over any change** | `docs/SELF_REVIEW.md`. **Mandatory.** |

## Rules
1. **Zero direct dependencies in domain code.** Every library sits behind its facade@@IF backend@@ (`app/facades/*`)@@ENDIF_INLINE@@@@IF frontend@@ (`web/lib/*`, `web/ui/*`)@@ENDIF_INLINE@@. The import rules enforce this.
@@IF agents@@
2. **Every model goes through LiteLLM by alias** (`config/models.yaml`; each alias's model is `MODEL_<ALIAS>` in `.env`). LLMs never compute numbers; deterministic code does.
@@ENDIF@@
3. **Files stay at 400 lines or fewer.** Split before you reach the limit.
@@IF frontend@@
4. **Big UI changes need an approved design artifact first.** Use the `DESIGN.md` tokens only, and list every asset in `web/ATTRIBUTIONS.md`.
@@ENDIF@@
5. **Logs use the structured schema** with registered events. No `print` or `console`. Never log secrets or personal data.
6. **No silent fallbacks.** Bad config fails at boot.
7. **Tests ship with the code.**@@IF agents@@ Agent changes ship with their eval set.@@ENDIF_INLINE@@
8. @@IF changelog@@**Every change gets a `CHANGELOG.md` entry under Unreleased.**@@ENDIF_INLINE@@@@IF !changelog@@**The commits are the change log:** Conventional Commits that say why, and a `Deploy notes:` footer for anything a deployer must do.@@ENDIF_INLINE@@ Versions follow Semantic Versioning: dev → beta → rc → 1.0.0.
9. **Working material stays out of the repo.** Mocks, screenshots, reports and run outputs go in `../@@PROJECT_SLUG@@-notes/`, and scripts write to `/tmp` by default.
10. **Leave it tidy.** `make check` must pass, and the self-review must be done before every handover. It ends with its handover message.

## Git
The details are in `docs/guidelines/versioning.md`.
- **Never push to `main`.** Work on a `feature/<scope>-<slug>` or `bugfix/<scope>-<slug>` branch and raise a PR to `main`. The user merges it.
- **The main checkout stays on `main`.** Branch work happens in a git worktree.
- **Conventional Commits** for every commit message.
@@IF ci@@- **A PR is ready only when its CI is green, with its jobs run.** A run whose jobs were all skipped (one queued after the branch merged, say) proves nothing. If CI doesn't run on PR branches by itself, queue the run on the branch and report its result.@@ENDIF_INLINE@@@@IF !ci@@- **A PR is ready only when `make check` passes.** There's no CI yet: say so in the PR.@@ENDIF_INLINE@@

## Working rules
Chosen at setup; change them here. The other docs point here.
@@WORKING_RULES@@

## Docs that must stay true
Update these in the same change that makes them wrong:
- `README.md` and `docs/HANDOFF.md` (the state, and the next steps in order);
@@IF changelog@@
- `CHANGELOG.md`;
@@ENDIF@@
- `docs/guidelines/` and `docs/adr/`, when a rule or a decision changes;
- `PRODUCT.md`@@IF ui@@ and `DESIGN.md`@@ENDIF_INLINE@@.
