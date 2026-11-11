# Versioning, changelog and commits

## Semantic Versioning 2.0.0

| Stage | Versions | Python (PEP 440) |
|---|---|---|
| **dev** | `0.MINOR.PATCH-dev.N` | `0.1.0.dev1` |
| **beta** | `1.0.0-beta.N` | `1.0.0b1` |
| **rc** | `1.0.0-rc.N` | `1.0.0rc1` |
| **release** | `1.0.0` | `1.0.0` |

- **Why dev is on 0.x:** pre-release labels sort alphabetically, so `1.0.0-dev` would sort after `1.0.0-beta`. Putting dev on `0.x` keeps the order correct.
- **During dev:**
  - `feat` bumps **MINOR**, and so do breaking contract changes (API, schema);
  - `fix` bumps **PATCH**;
  - each build you approve on the same base version bumps `-dev.N`.
- **One product version,** kept in step across `package.json` and `pyproject.toml` (using the Python spelling there).
- **Tags** take the form `v<version>`, created only with the user's approval.

## CHANGELOG.md (Keep a Changelog 1.1.0)
- Every change goes under **Unreleased**, grouped as Added, Changed, Deprecated, Removed, Fixed or Security.
- A release moves those entries under `## [version] - YYYY-MM-DD`.
- **Enforced:** the CI job `changelog` fails a PR that changes anything outside `docs/` without touching `CHANGELOG.md`.

## Conventional Commits
- **Format:** `type(scope): summary`.
- **Types:** `feat`, `fix`, `docs`, `refactor`, `test`, `perf`, `build`, `ci`, `chore`.
- **Breaking changes:** use `!`.
- **The body** explains *why*. No `Co-Authored-By` trailer.
- **Branches:** `feat/<scope>-<slug>`, `fix/<scope>-<slug>`.
- **`main`** is protected: green CI, 1 review, linear history.
