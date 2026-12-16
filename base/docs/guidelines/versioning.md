# Versioning@@IF changelog@@, changelog@@ENDIF_INLINE@@ and commits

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

@@IF changelog@@
## CHANGELOG.md (Keep a Changelog 1.1.0)
- Every change goes under **Unreleased**, grouped as Added, Changed, Deprecated, Removed, Fixed or Security.
- A release moves those entries under `## [version] - YYYY-MM-DD`. Cut a version only at a milestone the user approves.
- **Enforced:** the CI job `changelog` fails a PR that changes anything outside `docs/` without touching `CHANGELOG.md`.
@@ENDIF@@
@@IF !changelog@@
## The git history is the change log
Chosen at setup in place of a change log file: the commit messages are the record, so they must read well on their own.
- **A release's notes** come from the history: `git log --no-merges --format='- %s' v<last>..HEAD`, grouped by type, go in the annotated tag's message (`git tag -a`)@@IF ci=github@@ and the GitHub release@@ENDIF_INLINE@@. Cut a version only at a milestone the user approves.
- **Anything a deployer must do** (a migration, a new environment variable, a manual step) goes in a `Deploy notes:` footer of the commit that needs it.
@@IF ci@@
- **Enforced:** the `commit-msg` hook refuses a commit whose subject isn't a Conventional Commit, and the CI job `commits` fails a PR that has one.
@@ENDIF@@
@@ENDIF@@

## Conventional Commits
- **Format:** `type(scope): summary`.
- **Types:** `feat`, `fix`, `docs`, `style`, `refactor`, `test`, `perf`, `build`, `ci`, `chore`, `revert`. The subjects git writes itself (`Merge …`, `Revert "…"`, `Reapply "…"`) pass as they are.
- **Breaking changes:** use `!`.
- **The body** explains *why*.

## Branches, commits and PRs
The working rules in `AGENTS.md` apply throughout.
1. **Branch** from `main`: `feature/<scope>-<slug>` or `bugfix/<scope>-<slug>`. Work in its own worktree, so the main checkout stays on `main`:
   `git worktree add ../@@PROJECT_SLUG@@-wt-<topic> -b <branch> origin/main`.
2. **Check the working rules** for who approves a commit, a tag and a push.
3. **Commit.** Run the formatters before you stage. Then run `git commit … && git log --oneline -1`, and stop if the hash didn't change: a hook refused the commit. Never pipe hook output through `grep` or similar, where a refusal can hide.
4. **Push the branch,** and check that `git log -1 origin/<branch>` matches your local tip.
5. **Raise a PR to `main`** and fill in its template. @@IF ci@@**It's ready only when its CI is green.** If CI doesn't run on PR branches by itself, queue the run on the branch@@ENDIF_INLINE@@@@IF ci=azure@@ (`az pipelines run --branch <branch>`)@@ENDIF_INLINE@@@@IF ci@@ and report its result. A local run on a different OS doesn't stand in for the CI runner.@@ENDIF_INLINE@@@@IF !ci@@**It's ready only when `make check` passes;** there's no CI yet, so say so in the PR.@@ENDIF_INLINE@@
6. **The user merges**@@IF rule-merge-commits@@, with a normal merge commit@@ENDIF_INLINE@@.@@IF rule-tidy-after-merge@@ Then run `make tidy`.@@ENDIF_INLINE@@ After the merge, check `main`'s CI run.

**Also:**
- **`main` is protected:** @@IF ci@@green CI and @@ENDIF_INLINE@@one review. Changes arrive only by PR.@@IF rule-merge-commits@@ Don't require linear history, because it forbids merge commits.@@ENDIF_INLINE@@
