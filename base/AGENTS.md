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
| Product facts and design system | `PRODUCT.md`@@IF frontend@@ · `DESIGN.md`@@ENDIF_INLINE@@ |
| Claude setup, subagents, workflow, commits | `docs/guidelines/claude-code-setup.md` |
| Versioning and changelog | `docs/guidelines/versioning.md` |
| **Before handing over any change** | `docs/SELF_REVIEW.md`. **Mandatory.** |

## Rules
1. **Zero direct dependencies in domain code.** Every library sits behind its facade@@IF backend@@ (`app/facades/*`)@@ENDIF_INLINE@@@@IF frontend@@ (`web/lib/*`, `web/ui/*`)@@ENDIF_INLINE@@. The import rules enforce this.
@@IF agents@@
2. **Every model goes through LiteLLM by alias** (`config/models.yaml`). LLMs never compute numbers; deterministic code does.
@@ENDIF@@
3. **Files stay at 400 lines or fewer.** Split before you reach the limit.
@@IF frontend@@
4. **Big UI changes need an approved design artifact first.** Use the `DESIGN.md` tokens only, and list every asset in `web/ATTRIBUTIONS.md`.
@@ENDIF@@
5. **Logs use the structured schema** with registered events. No `print` or `console`. Never log secrets or personal data.
6. **No silent fallbacks.** Bad config fails at boot.
7. **Tests ship with the code.**@@IF agents@@ Agent changes ship with their eval set.@@ENDIF_INLINE@@
8. **Never commit, tag or push without the user's explicit approval.** Use Conventional Commits, with no `Co-Authored-By` trailer.
9. **Every change gets a `CHANGELOG.md` entry under Unreleased.** Versions follow Semantic Versioning: dev → beta → rc → 1.0.0.
10. **Leave it tidy.** `make check` must pass, and the self-review must be done before every handover.
