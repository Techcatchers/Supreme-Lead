# Handoff: where we are

**Project:** @@PROJECT_NAME@@. Generated on @@DATE@@ from project-template v@@TEMPLATE_VERSION@@.

**Stack:** @@CHOICES@@.

## State
- **Fresh scaffold:** there's no feature code yet.
- **Not yet confirmed:** `PRODUCT.md`@@IF frontend@@ and `DESIGN.md` v0@@ENDIF_INLINE@@ still need your confirmation.

## Next steps
1. **Day 0** (`docs/guidelines/day0.md`): run `make setup && make check`. The checks pass when VS Code shows 0 problems@@IF ci@@ and CI is green on the first PR@@ENDIF_INLINE@@. Then release `0.1.0-dev.1`@@IF changelog@@ in `CHANGELOG.md`@@ENDIF_INLINE@@@@IF !changelog@@ as an annotated tag, once the user approves@@ENDIF_INLINE@@.
2. **Fill in `PRODUCT.md`** with confirmed product facts.
@@IF frontend@@
3. **Design:** the `designer` produces the design system v0 and the first screens as artifacts, for your approval.
@@ENDIF@@
4. **First ADRs:** the `architect` writes one for each foundational decision still open.
@@EXTRA_TASKS@@

## Working rules
- `AGENTS.md`, `docs/guidelines/` and `docs/SELF_REVIEW.md` apply at all times.
- **Before every handover,** go through `docs/SELF_REVIEW.md` and end with its handover message.
- **The working rules in `AGENTS.md`** apply. Work on a `feature/*` or `bugfix/*` branch in a worktree, and raise a PR to `main`. The user merges it.
- **Keep this file current** in the same change: the state, what's not yet confirmed, and the next steps in order.
