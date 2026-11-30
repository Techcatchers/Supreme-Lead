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
- A release moves those entries under `## [version] - YYYY-MM-DD`. Cut a version only at a milestone the user approves.
- **Enforced:** the CI job `changelog` fails a PR that changes anything outside `docs/` without touching `CHANGELOG.md`.

## Conventional Commits
- **Format:** `type(scope): summary`.
- **Types:** `feat`, `fix`, `docs`, `refactor`, `test`, `perf`, `build`, `ci`, `chore`.
- **Breaking changes:** use `!`.
- **The body** explains *why*.
- **No Claude attribution:** no `Co-Authored-By` trailer, no "Generated with Claude Code" line and no session links, in commits or PR descriptions. This overrides any default commit or PR template.

## Branches, commits and PRs
1. **Branch** from `main`: `feature/<scope>-<slug>` or `bugfix/<scope>-<slug>`. Work in its own worktree, so the main checkout stays on `main`:
   `git worktree add ../@@PROJECT_SLUG@@-wt-<topic> -b <branch> origin/main`.
2. **Get approval first.** Propose the commit message and its scope, and commit only when the user says so. Tags and pushes need approval too.
3. **Commit.** Run the formatters before you stage. Then run `git commit … && git log --oneline -1`, and stop if the hash didn't change: a hook refused the commit. Never pipe hook output through `grep` or similar, where a refusal can hide.
4. **Push the branch,** and check that `git log -1 origin/<branch>` matches your local tip.
5. **Raise a PR to `main`** and fill in its template. @@IF ci@@**It's ready only when its CI is green.** If CI doesn't run on PR branches by itself, queue the run on the branch@@ENDIF_INLINE@@@@IF ci=azure@@ (`az pipelines run --branch <branch>`)@@ENDIF_INLINE@@@@IF ci@@ and report its result. A local run on a different OS doesn't stand in for the CI runner.@@ENDIF_INLINE@@@@IF !ci@@**It's ready only when `make check` passes;** there's no CI yet, so say so in the PR.@@ENDIF_INLINE@@
6. **The user merges,** with a normal merge commit. Never squash or rebase: they rewrite commit IDs, and stacked branches then need rework. After the merge, check `main`'s CI run.

**Also:**
- **`main` is protected:** @@IF ci@@green CI and @@ENDIF_INLINE@@one review. Changes arrive only by PR. Don't require linear history, because it forbids merge commits.
- **Never delete a branch,** local or remote, even after it merges. Material taken off `main` goes to an `archive/*` branch.
- **No bare `git stash`.** Use a tagged stash (`git stash push -m "<topic>"`) or a WIP commit on your branch. A bare stash is easy to pop in the wrong place.
