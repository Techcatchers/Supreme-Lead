# 0001: Release the template as an open-source starter kit for agent projects

**Status:** Accepted (7 Dec 2026); D3, D5, D6, D7 and D10 built. The repo goes public on GitHub (the user, 7 Dec).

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
2. **Being built by coding agents such as Claude Code, quickly and with few tokens:** D8 and D10. Above all at setup: a coding agent that starts a project from the template runs a script and checks the result, where one starting from nothing writes, debugs and has to remember every file, hook and CI job itself (the user, 7 Dec). Every session's loading cost comes second.

### D3. The agent core is generated, not described
With `agents=adk` or `langgraph`, a new project gets a working core, about 500 lines. It is written for the template from the patterns a production project proved (a model facade, a runtime with a retry, evals that replay), with nothing copied from that project's domain.

| Piece | Where | What it does |
|---|---|---|
| Model facade | `app/facades/llm.py` (142 lines; built 7 Dec) | Loads `config/models.yaml` into one LiteLLM Router, with a timeout per alias and the Router's retries. Bad config fails at boot (`llm.check()` in the API's startup): an unset `MODEL_` variable or a provider key the model needs, each named. `complete(alias, messages, output=Model)` returns a validated pydantic object. Each call is logged through the logging facade: alias, model, tokens, cost, latency, never the text. The only module that imports `litellm`, by an import contract. |
| Runtime adapter | `app/agents/runtime/` (built 7 Dec: `spec.py` 71 lines, shared; ADK 92; LangGraph 140) | `run(spec, text) -> Result[T]`, the same `Spec` for both frameworks, so an agent and its eval are written once: the reply parsed into the spec's output model, one retry that says what was wrong, at most `CALLS` (10) model calls a run, then a *finding* rather than a crash (the guideline's §4, as code). Every model call goes through the facade by alias, so it is logged and replayed: ADK's `LiteLlm` gets the alias's real model string and a client that calls `llm.acompletion`; LangGraph's `answer` node calls it directly. The output model is ADK's `output_schema`, and LangGraph's `response_format` when there are no tools. One test file, `tests/test_runtime.py`, runs unchanged on both. The only package that imports the framework, by an import contract. |
| An example agent, fact-checked | `app/agents/answer/` (26 lines and a prompt), `runtime/grounding.py` (109, shared; built 7 Dec) | Answers a question from the sources it's given, and only from them; the runtime fact-checks every answer against the same sources (`run(spec, text, facts=)`), retries once below `GROUNDED` (0.8), then returns a finding. The check is the way ADK's `hallucinations_v1` works: code splits the reply into sentences, a judge on the `fast` alias names the sources that state each one, and a skipped sentence or a made-up source counts against it, so a careless judge fails an answer, never passes it. **ADK** runs it through ADK 2.16's native `GroundingPlugin` with our judge as its backend (citations on the response as `grounding_metadata`; Vertex AI's Check Grounding API is the one-line swap on Google Cloud); **LangGraph**'s `check` node calls the same judge. Small enough to delete once a real agent exists. An agent that passes no facts pays nothing for it, so it isn't a setup question (the user asked, 7 Dec). |
| Evals | `evals/` (176 lines; built 7 Dec) | `conftest.py`'s `results` fixture writes each result as JSONL with the alias, prompt hash, dataset version, git SHA and mode. `test_answer.py` runs the example agent over `datasets/answer.jsonl` (10 cases, 3 adversarial) with code scorers and a 0.8 threshold. **Replay:** the same fixture file wraps the facade's Router, so every model call plays back its recording in `evals/recordings/` through LiteLLM's `mock_response`, on the facade's own parsing and logging path; `make check` and CI run it with no key. `make eval LIVE=1` calls the models `.env` names and records. The template's recordings were made on a local `ollama/llama3.1`, one set per framework, since each sends its own messages. The runtime adapters must send the framework's model calls through the facade's Router, or replay won't see them. |
| Unit tests | | Use `mock_response` too. No hand-written fake model. |

**Left out on purpose:**
- OpenTelemetry tracing: the logs carry a run ID, and ADK's `--otel_to_cloud` is in the guideline;
- budgets and token caps;
- an LLM judge beyond the `fast` alias the guideline names;
- embeddings.

Each is one PR when a project needs it.

### D4. Models are set in `.env`, for any provider (decided, 7 Dec)
Any model LiteLLM supports, for each alias, set in `.env` alone: changing a model or a provider never touches code or `config/models.yaml`.
- **`config/models.yaml`** names the aliases (`workhorse`, `everyday`, `fast`) and reads each one's model from `.env`: `model: os.environ/MODEL_WORKHORSE`, with an optional `MODEL_WORKHORSE_API_BASE` (Ollama, a proxy, Azure). Provider keys use LiteLLM's own variable names (`ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, `GEMINI_API_KEY` and so on), so the file names no provider.
- **No project prefix on the model variables** (the user, 7 Dec): `MODEL_<ALIAS>` is the same in every project, so a model line copies between projects, and the alias, not a vendor, is the name. The app's own settings keep the project's env prefix.
- **The facade resolves every `os.environ/` reference at boot** and fails, naming the variable, when a `MODEL_` one is unset; an unset address is left out. There's no silent default model. Then LiteLLM's `validate_environment` names any provider key a chosen model needs. It checks variables only: a cloud sign-in (Vertex's application-default credentials, an AWS profile) is checked at the first call, and so is a provider LiteLLM doesn't know.
- **`make setup` writes `.env`** from `.env.example` when there's none, and `.env` never overrides a variable the environment already sets.
- **Setup asks for the provider** (`--models=anthropic|openai|gemini|bedrock|vertex|azure-openai|ollama`, default `anthropic`) only to fill `.env.example` with that provider's current IDs and key names. Model IDs are checked at release.
- **Adding an alias** is one entry in `models.yaml` and one line in `.env`.

### D5. The working rules are defaults the user reviews (decided, 7 Dec)
Setup shows the working rules as defaults, and the user keeps, switches off, rewords or adds to them before anything is written; a coding agent does the same through flags (D10). Built on 7 Dec: `rules.py`, `ask.py` and the project's `AGENTS.md` "Working rules" section.
- **The defaults:**
  - never commit, tag or push without approval;
  - no AI attribution;
  - merge commits only;
  - never delete a branch;
  - `make tidy` once a branch merges (added on 7 Dec);
  - no bare `git stash`;
  - `git log -1` after a commit;
  - every subagent names its model, Opus at most, never Fable or `inherit`.
- **Written once:** the chosen rules are the project's `AGENTS.md` list, and every other doc points there or tests `rule-<key>`. A switched-off rule leaves no line, doc mention or permission behind. A reworded rule is the user's own, and what the template enforced for the old wording goes too, said at the review. The selftest checks both.
- **`make tidy`** removes the worktrees of branches merged into `main`: a branch just made from `main`, or a worktree with changes, stays. With Docker, it also removes this project's stopped containers, untagged images and week-old build cache. It never touches named volumes: `docker volume prune` would delete a stopped stack's database.
- **The defaults change by demand:** one entry in `rules.py`'s `RULES` and a CHANGELOG line, as more teams use the kit.
- **The engineering rules aren't on the list:** facades, the 400-line cap, tests, the CHANGELOG, PRs to `main`, worktrees, working material outside the repo, CI that really ran. The gates depend on them.

### D6. The template tests itself in CI
A workflow on the template repo:
1. `--selftest`;
2. renders a full ADK project and a LangGraph API project;
3. runs `make check`, `make audit` and `make eval` (replay) in each.

That's the claim a visitor needs to trust: what it generates is green. **Built 7 Dec on GitHub Actions** (the user's choice): `.github/workflows/ci.yml`, a selftest job and a render job per project, which runs what a new user runs on day 0 (`make setup`, then `make check` with the eval's replay, then `make audit`). The ADK project has Next.js, so the web half of `make check` runs too. It runs once the public remote exists.

### D7. Cleanup before the first public tag
- The README leads with a quick start that runs in five minutes with `ollama`.
- `CONTRIBUTING.md` (adding a pack, already in the README, moves there) and `SECURITY.md` (where to report).
- `0.3.0-dev.1` for the agent core; `1.0.0-beta.1` at the first public tag.

Done on 7 Dec: the short-prefix formatting fix, the licence, and the README's and CHANGELOG's references to the project the template was first used on. **Then built, 7 Dec:** the quick start (an ADK API project, `make check` on replayed recordings, then the example agent on a local `llama3.1`), `CONTRIBUTING.md`, `SECURITY.md` (GitHub's private vulnerability reporting, so no address is published) and `1.0.0-beta.1`. The agent core's `0.3.0-dev.1` folded into it: the public release came the same day.

### D8. Few tokens for the coding agent
**At setup, first.** Measured on 7 Dec (Sonnet, three runs per arm, the README's "Benchmarks"): a fresh session with the template had a full-stack agent project installed and green in 2.1 to 2.6 minutes and 6 or 7 model turns, with no fix rounds, scoring 36.5 of a 37-item checklist written before any run. Sessions building the same request from nothing took 4.4 to 8.7 minutes and 11 to 14 turns, with 2 to 4 fix rounds, and scored 25 to 27. At the least, that is 1.7 times the time, 1.6 times the input tokens and 5.3 times the output. Every one of them left out import boundaries, the length cap, the branch guard, model-call logging, the key check, evals, subagents and the CHANGELOG. So the saving at setup is about half the tokens and time, and the larger one is what a session starting from nothing doesn't think to add.

**Then every session.** Measured on 7 Dec:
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
- **Changed 19 Dec (the user): the public repo keeps the history, rewritten.** A separate clone of `main` is rewritten: every commit's author and committer become the identity the user picked, and the internal names are replaced in every old file and commit message. Every blob and message in the rewritten history is then searched for them, and the rewritten tip's tree must equal `main`'s. This repo keeps its own history privately, as before; only `main` goes public, so the feature branches' names stay here.
- **Done 7 Dec, for `1.0.0-beta.1`:** the file check found nothing. **Left, at the push:** rewrite the clone (above), push its `main`, then in the repo's settings turn on private vulnerability reporting (`SECURITY.md` points to it) and protect `main`.

### D10. A new Claude session can start a project (decided, 7 Dec; built)
Most teams will start a project by opening Claude Code in the template. So that costs few tokens and no guessing:
- **The template's own `AGENTS.md`** (with `CLAUDE.md` importing it) gives the five steps: get the questions, ask the user, review the working rules, run the script with flags, check the result. It also tells how to change the template.
- **`init_project.py --questions`** prints every question, option, default and condition, the working rules and their flags, as about 5,000 characters of JSON. That's instead of the agent reading about 550 lines of script.
- **Every answer is a flag,** so the agent never drives an interactive prompt.

### D11. Projects keep up with the template (built 19 Dec 2026)
The same setup across projects, updated over time, needs a way back from the template into a project made months ago. `.template.json` already records the version, every answer and the chosen rules. **`init_project.py --update <project>`** re-renders those answers with today's template into a temporary directory and applies the difference on a `chore/template-<version>` branch in the project, for the user to review as a PR. A file the project has changed since setup comes out as a conflict to resolve, never overwritten.

**As built:** the difference is a git merge. Each update commits the new render onto a `template` branch in the project, whose first commit is the setup commit (the template's output before anyone changed it), and merges that into the review branch, so git's three-way merge keeps the project's changes. What `make setup` adds (the lockfiles, the vendored skills) stays as the setup commit had it. A rule kept as worded takes today's wording. `.template.json` now records the rules switched off, so a later update can tell them from rules the template adds. Projects made before that record don't get new rules, and the update says so.

## Build order
1. D3 with D4: the facade reading every model from `.env` (built 7 Dec) and the evals with replay, then the runtime adapter for ADK, then for LangGraph, then the example agent with its fact-check (all built 7 Dec). Each step generates a project that passes `make check` and `make eval`.
2. D6: the template's CI (built 7 Dec), then D7's docs (built 7 Dec) and D9's check (done 7 Dec). The fresh history and the push come last.
3. **After the public release:**
   - D4's provider question for `.env.example`;
   - D11's project updates (built 19 Dec 2026);
   - D8's cap on what every session loads, and quiet commands: deferred by the user (7 Dec), since a new project loads about 1,800 tokens and the growth shows only as a project ages. Add the cap when a project's `HANDOFF.md` shows it, and quiet output only if a measurement says it matters.

## Open questions
- **The name:** `project-template` is generic; a public repo needs one people can find. Nothing in the repo names its remote, so the name is free to pick at the push. **Decided 19 Dec 2026 (the user): Supreme Lead**, `Techcatchers/Supreme-Lead` on GitHub and `supreme-lead` as the command. The idea: a tech lead sets the standard for a team, and Supreme Lead sets it organization-wide. The tagline: *"Best practices from the first commit, not the fiftieth. Organization-wide."* `NOTICE`, `AGENTS.md`, the first-commit message and the generated `Makefile`, `HANDOFF.md` and `CHANGELOG.md` now use the name.
