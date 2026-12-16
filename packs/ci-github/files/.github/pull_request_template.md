## What and why
<!-- 1–3 lines. Link the issue or ticket. -->

## Design artifact / ADR
<!-- The approved design's folder name (kept outside the repo, in ../@@PROJECT_SLUG@@-notes/design/), the docs/adr/... link, or "n/a". -->

## Self-review (docs/SELF_REVIEW.md)
- [ ] Scope: only what was asked
- [ ] Own diff read in full
- [ ] Tests added, and **run** (evidence below)
- [ ] `make check` passes
- [ ] Architecture rules: facades, at most 400 lines
- [ ] UI: tokens only, axe 0, every state covered (if UI changed)
- [ ] No secrets or personal data; logs use registered events
@@IF changelog@@
- [ ] `CHANGELOG.md` updated under Unreleased
@@ENDIF@@
@@IF !changelog@@
- [ ] Every commit is a Conventional Commit that says why (the history is the change log)
@@ENDIF@@
- [ ] The working rules in `AGENTS.md` followed

## Verification evidence
<!-- Commands and results; screenshots for UI. -->

## Not done / risks / follow-ups
