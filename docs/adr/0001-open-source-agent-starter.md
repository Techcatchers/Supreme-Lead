# 0001: Release the template as an open-source starter kit for agent projects

**Status:** Accepted (7 Dec 2026), except D5 (proposed) and the remote and name (later).

## Context
The template already sets a project up well for coding agents: `CLAUDE.md` and `AGENTS.md`, subagents, path rules, the self-review, gates, two CI providers, Terraform for three clouds, design tokens with a contrast check, and a dependency audit.

What it doesn't do yet is set up the agent itself. `agents=adk|langgraph` adds 153 lines, almost all guidance:
- `app/agents/runtime/__init__.py` is a docstring;
- `litellm` is a dependency, but no generated file imports it, though the setup question promises "LiteLLM model facade + evals";
- `make eval` prints "No evals yet", and the evals README describes result records that no code writes.

## Decisions

### D1. Apache-2.0 (decided, 7 Dec)
`LICENSE` is the canonical text and `NOTICE` names "The project-template authors": no person or employer. The skills a generated project fetches keep their own licences (Cloudflare's `security-audit` and Vercel's `web-design-guidelines`, MIT; Impeccable, Apache-2.0, installed and not committed); the README's Skills table lists them.

### D2. "For agents" means two things (decided, 7 Dec)
1. **Building AI agent applications:** D3 and D4.
2. **Being built by coding agents such as Claude Code, quickly and with few tokens:** D8. The existing Claude Code setup is the start.

### D3. The agent core is generated, not described
With `agents=adk` or `langgraph`, a new project gets a working core, about 500 lines. It is written for the template from the patterns a production project proved (a model facade, a runtime with a retry, evals that replay), with nothing copied from that project's domain.

| Piece | Where | What it does |
|---|---|---|
| Model facade | `app/llm/` (~150 lines) | Loads `config/models.yaml` into one LiteLLM Router. Bad config fails at boot: an unknown alias, a missing `os.environ/` reference, a malformed entry. `complete(alias, messages, output=Model)` returns a validated pydantic object. Each call is logged through the logging facade: alias, tokens, cost, latency, tries. A deadline per alias. The only module that imports `litellm`. |
| Runtime adapter | `app/agents/runtime/` (~120) | `run(spec, input) -> Result[T]`: the framework's agent (ADK) or graph node (LangGraph) on the facade's models, the reply parsed into the spec's output model, one retry that says what was wrong, then a *finding* rather than a crash (the guideline's §4, as code). The only package that imports the framework. |
| An example agent | `app/agents/example/` (~60) | A prompt in `prompts/*.md`, an output model, a citation check in code, and its test. Small enough to delete once a real agent exists. |
| Evals | `evals/` (~150) | `harness.py` writes each result as JSONL with the alias, prompt hash, dataset version and git SHA (what the evals README promises). `test_smoke.py` runs over `datasets/smoke.jsonl` with a code scorer and a threshold. **Replay:** recorded replies in `evals/recordings/` play back through LiteLLM's `mock_response`, so CI runs the evals with no API key; `make eval LIVE=1` calls the models and records. |
| Unit tests | | Use `mock_response` too. No hand-written fake model. |

**Left out on purpose:**
- OpenTelemetry tracing: the logs carry a run ID, and ADK's `--otel_to_cloud` is in the guideline;
- budgets and token caps;
- an LLM judge beyond the `fast` alias the guideline names;
- embeddings.

Each is one PR when a project needs it.

### D4. The model provider is a setup question
`--models=anthropic|openai|gemini|bedrock|vertex|azure-openai|ollama`, default `anthropic`. It writes the three aliases (`workhorse`, `everyday`, `fast`) with that provider's current IDs and `.env.example`'s keys. `ollama` runs locally and needs no key, which is the easiest first run. Model IDs are checked at release and dated in the file (today's `fast` names a dated Haiku ID).

### D5. The house rules become a profile (proposed)
`--rules=standard|house`. **Proposed default for the public kit: `standard`.**
- **Both:** the gates, the self-review, the CHANGELOG, `feature/*` and `bugfix/*` branches with PRs to `main`, worktrees, working material outside the repo, and "CI is green only when its jobs ran".
- **`house` only:**
  - commits, pushes and tags wait for the user's approval;
  - no Claude attribution;
  - never delete a branch;
  - merge commits only, never squash or rebase;
  - a tagged `git stash` only;
  - `git log -1` after every commit;
  - every subagent names its model: Opus at most, never Fable, never `inherit`;
  - `.claude/settings.json`'s denies that enforce these.

### D6. The template tests itself in CI
A workflow on the template repo:
1. `--selftest`;
2. renders a full ADK project and a LangGraph API project;
3. runs `make check`, `make audit` and `make eval` (replay) in each.

That's the claim a visitor needs to trust: what it generates is green. The provider follows the public remote (later).

### D7. Cleanup before the first public tag
- The README leads with a quick start that runs in five minutes with `ollama`.
- `CONTRIBUTING.md` (adding a pack, already in the README, moves there) and `SECURITY.md` (where to report).
- `0.3.0-dev.1` for the agent core; `1.0.0-beta.1` at the first public tag.

Done on 7 Dec: the short-prefix formatting fix, the licence, and the README's and CHANGELOG's references to the project the template was first used on.

### D8. Few tokens for the coding agent
**Measured on 7 Dec:**
- **At the start, about 1,800 tokens:** a fresh full-stack project loads `CLAUDE.md`, `AGENTS.md` and `docs/HANDOFF.md` into every session, about 7,200 characters.
- **Loaded on demand:**
  - rules, which are path-scoped;
  - guidelines, about 58,000 characters, read only when needed;
  - subagent prompts, about 10,000, read when spawned.
- **After three weeks, about 18,000 tokens:** the production project the template came from had grown its `HANDOFF.md` to 72,000 characters, imported into every session. Ten times the start, paid on every turn.

**So:**
- **A budget on what every session loads.** A pre-commit hook in generated projects fails when `CLAUDE.md`, `AGENTS.md` and `HANDOFF.md` together pass 12,000 characters (about 3,000 tokens). `HANDOFF.md` holds the state and the next steps only, and history goes to `CHANGELOG.md` and the ADRs, which are read on demand. The budget and the files are in `.template.json`, so a project can raise it knowingly.
- **Quiet commands.** `make check`, `make audit` and `make eval` print a line per gate and the output of a failure only: a passing run's output is what an agent reads and pays for most often.
- **The core exists.** D3 itself saves the most: every agent project otherwise has the coding agent write and debug its own facade, runtime and eval harness.
- **Names an agent can find.** One facade per concern and the 400-line cap keep a search to one file; the guidelines name every doorway's path.

### D9. No work-related data (decided, 7 Dec)
- **Files:** a check before each public tag, by hand, searches for the employer's and its clients' names, people's names and addresses, internal project names, and cloud project, account and organization IDs. The search terms stay outside the repo: listing them in a script would publish them.
- **Git history:** this repo's commits carry a work address and an internal branch name. **The public repo starts from one fresh commit** under the identity the user picks, and this repo keeps its history privately.

## Build order
1. D3: the facade and evals with replay, then the runtime adapter for ADK, then for LangGraph, then the example agent. Each step generates a project that passes `make check` and `make eval`.
2. D8: the always-loaded budget hook and quiet commands.
3. D4: the provider question.
4. D5: the rules profile, once decided.
5. D6: the template's CI, then D7's docs. D9's check, the fresh history and the public tag come last.

## Open questions
- **The public remote:** the user defines it later. It decides D6's provider and the README's remote lines.
- **The name:** `project-template` is generic; a public repo needs one people can find.
