# 0004: Subagents when they pay, not a pipeline on every change

**Status:** Accepted (19 Dec 2026, the user).

## Context
A generated project's `CLAUDE.md` sent every change through a chain of subagents. A developer agent (`ui-dev` or `backend-dev`) built it, `qa-tester` tested it, and `code-reviewer` reviewed it; only the architect's and the designer's steps could be skipped. Five of the six agents run on Opus, and four of their descriptions said "Use proactively", which invites Claude Code to delegate on its own. So even a one-line fix started three or more subagents from an empty context.

Each subagent re-reads `AGENTS.md`, the guidelines and the code, and hands back only a summary. The user's intent, given in the main session, thins at every handoff. What's been published says the same:
- Anthropic measured agents at about 4 times the tokens of a chat, and multi-agent systems at about 15 times. It found that coding has fewer truly parallel tasks than research ("How we built our multi-agent research system", June 2025).
- One author's tests of Superpowers' subagent-driven flow on a change of about 200 lines measured 15 minutes and 60,000 tokens, against 5 minutes and 20,000 for plain Claude Code. Superpowers itself calls its subagent mode "most thorough" and its inline mode "cheapest".

What a subagent does buy is a context that isn't the author's. That's worth having for a review, for a decision or a design that comes before the code, for work that splits cleanly, and for output too noisy to keep in the main session.

## Decision
- **The main session builds and tests most changes itself,** writing the tests with the code, until `make check` passes.
- **`code-reviewer` reviews every change before the handover**, except a docs-only one: read-only, from fresh context. It stays "Use proactively".
- **`architect` and `designer` keep their gates:** a cross-cutting change, and a big UI change. They stay "Use proactively", since their triggers are already narrow.
- **`ui-dev` and `backend-dev` take a large, self-contained part,** or the two sides of a feature built in parallel against an agreed API contract. Their descriptions no longer offer them for every change in their folder.
- **`qa-tester` takes a big test pass:** end-to-end and accessibility suites, a new layer of tests, or triage of a noisy failing suite. It's no longer "Use proactively after any feature or fix".
- `docs/guidelines/claude-code-setup.md` says when a subagent pays and when it doesn't.

## Options rejected
- **Keep the pipeline.** It costs several cold starts on every change and hasn't been shown to find more defects than one session plus a fresh review.
- **Drop the subagents.** The fresh review, the ADR and the design gate earn their cost, and parallel work across `web/` and `app/` is real on a full-stack project.
- **Make the main session do everything, review included.** An author reviewing their own diff in the same context shares its blind spots.

## Consequences
- Fewer tokens and less waiting on most changes. A small change costs one review, not three or more cold starts.
- The agents stay, so a project can still split a large feature or run a big test pass.
- The template's numbers still cover setup only. **To measure:** in a fresh full-stack project, run one feature request (an endpoint, its UI and tests) five times each way, as one session with the review and as the old pipeline. Score each run on tokens, time and a hidden acceptance test. If the pipeline finds more defects for its cost, revisit this.
