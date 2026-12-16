# 0002: The CHANGELOG is a setup choice

**Status:** Accepted (16 Dec 2026).

## Context
Every project got `CHANGELOG.md`, a rule that each change adds an entry under Unreleased, and a CI job that fails a PR without one. For a product with outside users that's the point: curated release notes for people who don't read commits. For an internal tool or an agent service it repeats the git history. Entries conflict when branches merge, the step is easy to skip and then drifts, and a coding agent spends tokens keeping two records of one change. A project that dropped its CHANGELOG found that nothing read it that the history didn't already say.

## Decision
Setup asks `changelog` (`yes` by default, so a run without the flag makes what it always did), and the option labels give each choice's pros and cons:
- **`yes`:** the `changelog` pack's `CHANGELOG.md`, and the CI `changelog` job.
- **`no`:** the git history is the change log. Commits follow Conventional Commits and say why; anything a deployer must do goes in a `Deploy notes:` footer; release notes are `git log <last tag>..HEAD`, written into the annotated tag. The CI `commits` job fails a PR with a commit subject that isn't a Conventional Commit, because the history now carries what the CHANGELOG did.

Every doc, checklist and PR template that asked for an entry tests the `changelog` flag and says the other thing under `!changelog`. The selftest renders both and fails a `no` project with any mention of a CHANGELOG.

## Consequences
- The default stays `yes`. Flip it in `QUESTIONS` if most new projects turn out internal.
- Release notes for a `no` project are only as good as its commit messages, so the commit check is the gate that matters.
- Switching later is by hand: add or delete `CHANGELOG.md`, and swap the CI job and doc lines.
