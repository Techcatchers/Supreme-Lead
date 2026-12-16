# @@PROJECT_NAME@@

@@PROJECT_DESCRIPTION@@

## Quick start
```bash
make setup     # install tools and git hooks
make check     # lint + typecheck + tests (what CI runs)
```

**Stack:** @@CHOICES@@.

**More:**
- Guidelines: `docs/guidelines/`
- Claude Code setup: `CLAUDE.md` and `docs/guidelines/claude-code-setup.md`
- Changes: @@IF changelog@@`CHANGELOG.md`@@ENDIF_INLINE@@@@IF !changelog@@the git history (Conventional Commits; `docs/guidelines/versioning.md`)@@ENDIF_INLINE@@

## Contributing
Work on a `feature/*` or `bugfix/*` branch and raise a PR to `main`; never push to `main`. Go through `docs/SELF_REVIEW.md` before you hand over. Branches, commits and merges: `docs/guidelines/versioning.md`.
