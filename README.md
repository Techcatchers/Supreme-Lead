<div align="center">

# Supreme Lead

### Best practices from the first commit, not the fiftieth. Organization-wide.

**One command, and Claude Code (or any coding agent) starts on a full-stack AI-agent project that is already green:<br>linters, type checks, tests, evals, CI, security audits, Docker and Terraform, before a line of feature code.**

[![CI](https://github.com/Techcatchers/Supreme-Lead/actions/workflows/ci.yml/badge.svg)](https://github.com/Techcatchers/Supreme-Lead/actions/workflows/ci.yml)
[![Licence: Apache-2.0](https://img.shields.io/badge/licence-Apache--2.0-blue)](LICENSE)
[![Version](https://img.shields.io/badge/version-1.0.1-brightgreen)](CHANGELOG.md)
![Python 3.15](https://img.shields.io/badge/python-3.15-3776AB?logo=python&logoColor=white)
![Node 26](https://img.shields.io/badge/node-26-5FA04E?logo=nodedotjs&logoColor=white)
![Agents: ADK or LangGraph](https://img.shields.io/badge/agents-ADK%20%7C%20LangGraph-7c3aed)
![Built for Claude Code](https://img.shields.io/badge/built%20for-Claude%20Code-D97757)
[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/Techcatchers/Supreme-Lead/badge)](https://scorecard.dev/viewer/?uri=github.com/Techcatchers/Supreme-Lead)
[![OpenSSF Best Practices](https://www.bestpractices.dev/projects/18423/badge)](https://www.bestpractices.dev/projects/18423)
[![PRs welcome](https://img.shields.io/badge/PRs-welcome-brightgreen)](CONTRIBUTING.md)

[**Quick start**](#quick-start-an-agent-project-in-five-minutes) ·
[**For your organization**](#make-it-your-organizations) ·
[**Benchmarks**](#benchmarks) ·
[**How it compares**](#how-it-compares) ·
[**What you get**](#what-you-get) ·
[**Reference**](#reference)

</div>

> [!TIP]
> **The fastest way in:** in Claude Code, `/plugin install supreme-lead --marketplace Techcatchers/Supreme-Lead`, then `/supreme-lead:new`. It asks about your stack, shows you the working rules to keep or change, then builds the project and checks it's green.
>
> **Setting standards for more than one team?** [Fork it](https://github.com/Techcatchers/Supreme-Lead/fork) first, and [make it your organization's](#make-it-your-organizations): every team then starts from your standards, and keeps up with them.

## Why

A coding agent that starts from nothing writes a project that passes the checks it thought of. In our study, **every** from-scratch session left out import boundaries, a file-length cap, a guard against committing to `main`, a log of what each model call costs, a provider-key check at startup, evals, subagents and a changelog. Each gap is found later, usually by a person: a vulnerable package nobody audited, a model bill nobody can trace to a call, a commit straight to `main`.

Supreme Lead is the lead engineer who set the standards before the team arrived. It writes them as files, enforces them as gates, and hands your agent a project where the right way is the easy way.

|  ⏱️ **2.6×** |  🪙 **6×** |  🔁 **0** |  ✅ **36.5 / 37** |
|:---:|:---:|:---:|:---:|
| faster to green checks, on average | fewer output tokens, on average | fix rounds, against 2 to 4 from scratch | production checklist items, against 25 to 27 from scratch |

<sub>From six Claude Code sessions on Sonnet, 7 Dec 2026: [the study](#1-coding-agent-sessions-supreme-lead-vs-from-scratch), its method and its caveats.</sub>

## How it works

![How Supreme Lead makes a project: you ask, your agent reads the questions and asks you, init_project.py renders your choices, make setup and the first commit run, make check and make audit pass, and your agent builds features](docs/images/how-it-works.svg)

Your agent runs a script and checks the result. It doesn't write, debug and remember every file, hook and CI job itself, so the setup costs a few turns and about two thousand output tokens, and it doesn't depend on what the model remembers that day.

## Quick start: an agent project in five minutes

**You need:**
- Python 3.14 or later with a recent [uv](https://docs.astral.sh/uv/) (tested with 0.14.0; `make audit` fails on one as old as 0.5), which installs the project's Python 3.15;
- Node 26;
- git, with `user.name` and `user.email` set;
- [Ollama](https://ollama.com), with the model pulled: `ollama pull llama3.1` (a 4.9 GB download, not counted in the five minutes).

```sh
uvx supreme-lead new --name demo --yes --out ~/demo \
  --frontend none --docker no --ci none --cloud none --iac none
cd ~/demo
make check   # lint, types, 33 tests, and the example agent's eval replayed from its recordings: no key
```

No clone needed: `uvx` fetches the generator and runs it. **Or let Claude Code ask you the setup questions:** install the plugin in a Claude Code session (2.1.275 or later), then run its skill:

```text
/plugin install supreme-lead --marketplace Techcatchers/Supreme-Lead
/supreme-lead:new demo
```

**Later, to take the template's improvements:** `uvx supreme-lead@latest --update ~/demo` merges today's template into the project on a `chore/template-<version>` branch, for you to review as a PR. What you changed stays, and a file you and the template both changed is a conflict to resolve, never overwritten.

To change the template itself, clone it and run `python3 init_project.py` with the same flags.

That's a FastAPI backend with a Google ADK agent on LiteLLM, its guidelines, hooks and Claude Code setup, and a first commit. Now point the three model aliases at your local model (or put the same lines in `.env`) and ask the example agent a question:

```sh
export MODEL_WORKHORSE=ollama/llama3.1 MODEL_EVERYDAY=ollama/llama3.1 MODEL_FAST=ollama/llama3.1
export MODEL_WORKHORSE_API_BASE=http://localhost:11434 MODEL_EVERYDAY_API_BASE=http://localhost:11434 MODEL_FAST_API_BASE=http://localhost:11434
uv run python -c "import asyncio; from app.agents.answer import answer; print(asyncio.run(answer('When does the ferry leave?', ['The ferry leaves Pier 3 at 07:40 on weekdays.'])))"
```

It logs two model calls, the answer and its fact-check, then prints the answer, from the source alone, with the share of it the source states (`grounding=1.0`, all of it):

```
Result(output=Answer(answer='The ferry leaves Pier 3 at 07:40 on weekdays.', found=True), finding=None, grounding=1.0)
```

`make eval LIVE=1` runs the agent's whole eval live on your model, two injected sources included, and records the replies it got. Then open Claude Code in `~/demo`: `claude`.

<details>
<summary><b>Other starting points: the full stack, a LangGraph API, a Next.js site</b></summary>

<br>

```sh
alias supreme-lead='uvx supreme-lead@latest'

# Every default: ADK agents, Next.js with HeroUI, Docker, GitHub Actions, Terraform on AWS
supreme-lead new --name acme --yes

# A LangGraph API, with the git history as its change log
supreme-lead new --name acme --yes \
  --agents langgraph --frontend none --changelog no --cloud none --iac none

# A static Next.js site and nothing else
supreme-lead new --name acme --yes \
  --backend none --cloud none --iac none --docker no
```

Each writes `~/acme`, runs `make setup` and makes the first commit. Every question has a flag: `supreme-lead --help`, or `--questions` for all of them as JSON.

</details>

## Make it your organization's

A tech lead sets the standard for a team; a fork of Supreme Lead sets it for every team in the organization.

1. **[Fork it](https://github.com/Techcatchers/Supreme-Lead/fork).**
2. **Write your standards in:**
   - the working rules every project's `AGENTS.md` lists, in `rules.py`;
   - the guidelines, in `base/docs/guidelines/` and each pack's `docs/guidelines/`;
   - the defaults, in `init_project.py`'s questions;
   - a pack for each stack you support, in `packs/`.

   `python3 init_project.py --selftest` checks every combination still renders.
3. **Point it at your fork:** set `TEMPLATE_SOURCE` in `init_project.py` to your fork's URL (projects' update instructions use it), and the same URL in the plugin's skill, `plugin/skills/new/SKILL.md`. The selftest fails until the two agree.
4. **Teams start from your fork:** `uvx --from git+https://github.com/<org>/<fork> supreme-lead new`, or `/plugin install supreme-lead --marketplace <org>/<fork>` in Claude Code.
5. **When a standard changes,** each project runs `supreme-lead --update`. It gets a branch with your change, keeps its own work, and reviews it as a PR.

Sync your fork with this repo to take its fixes and new versions, and send back what other teams could use.

## Benchmarks

Every number below was measured, and comes with its method and its caveats. The Day-0 numbers can be rerun with one command.

### 1. Coding-agent sessions: Supreme Lead vs from scratch

The same request went to six fresh Claude Code sessions on Sonnet, three building from nothing and three using this template: *"a FastAPI backend, a Next.js frontend, AI agents with Google ADK on LiteLLM (models configurable in .env), Docker compose, GitHub Actions CI, Terraform for GCP, with linting, type checking, tests, pre-commit hooks and a Claude Code setup; get it to install with its checks passing."* Every project was then scored against a 37-item checklist written before any of them ran.

```text
█ up to the best run   ▒ up to the worst run           3 runs each, 7 Dec 2026

Time to green checks
  From scratch     ██████████████████▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒  4.4–8.7 min
  Supreme Lead     ████████▒▒                           2.1–2.6 min

Model turns
  From scratch     ██████████████████████▒▒▒▒▒▒         11–14
  Supreme Lead     ████████████▒▒                       6–7

Input tokens (mostly cache reads)
  From scratch     ████████████████████████▒▒▒▒▒▒▒      723–921 k
  Supreme Lead     ████████████▒▒▒                      375–442 k

Output tokens
  From scratch     ████████████████████████████▒▒▒      11.0–12.3 k
  Supreme Lead     █████                                1.9–2.1 k

Fix rounds (a check failed: edit, rerun)
  From scratch     ████████████████▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒     2–4
  Supreme Lead                                          0
```

| Per setup | From scratch (3 runs) | With Supreme Lead (3 runs) | Saving: at least / on average / up to |
|---|---|---|---|
| Time to green checks | 4.4 to 8.7 min | 2.1 to 2.6 min | 1.7× / 2.6× / 4.1× faster |
| Model turns | 11 to 14 | 6 to 7 | 1.6× / 2.0× / 2.3× fewer |
| Input tokens (mostly cache reads) | 723,000 to 921,000 | 375,000 to 442,000 | 1.6× / 2.1× / 2.5× fewer |
| Output tokens | 11,000 to 12,300 | 1,900 to 2,100 | 5.3× / 6.0× / 6.6× fewer |
| Fix rounds | 2 to 4 | 0 | none needed |
| What it made (tracked, lockfiles aside) | 39 to 43 files, 650 to 790 lines | 110 files, 4,233 lines | |
| Checklist score | 25 to 27 of 37 | 36.5 of 37 | 9.5 to 11.5 points more |

"At least" compares the template's slowest run with the fastest from-scratch run; "up to" compares the template's fastest with the slowest.

<details>
<summary><b>What every from-scratch project left out, and the caveats</b></summary>

<br>

**Every from-scratch project passed the checks it had set up, and every one of them left out:**
- import boundaries and a file-length cap;
- a guard against committing to `main`;
- on the agent side: anything keeping LiteLLM in one module, a log of each model call's tokens and cost, a provider-key check at startup, a logging facade, an eval entry point;
- for coding agents: subagents, path rules or guidelines, and a CHANGELOG.

Two of the three also had no dependency audit.

**Caveats:**
- **The checklist favours the template by design:** it is drawn from what the template sets up.
- **The from-scratch sessions may have had help.** They were started from another project whose agent rules were likely in their context.
- **The template's half point** was `make eval`, which had no evals at the time; evals with replay have since been added (`evals/README.md`).
- **The larger saving isn't in the table:** the turns a from-scratch project would still need to add the missing guards. That hasn't been measured.

</details>

### 2. Day 0, from `init_project.py` to green

What a person (or an agent) waits for, from `init_project.py` to a project that passes `make check` and `make audit`: no model calls, so these are the floor under any agent session. Measured on 19 Dec 2026 with [`bench/day0.py`](bench/day0.py).

```text
Seconds from init_project.py to green make check and make audit   (█ = 8 s)

Quick start (ADK API)
  cold caches   ██████████████           112 s
  warm (median) ████                     31 s
Full stack
  cold caches   ██████████████████████   176 s
  warm (median) ████████                 67 s
LangGraph API
  cold caches   █████████████            107 s
  warm (median) ████                     28 s
```

| | Quick start (ADK API) | Full stack | LangGraph API |
|---|---|---|---|
| **The choices** | ADK agents on FastAPI, nothing else | Every default: ADK, Next.js, Impeccable, Docker, GitHub Actions, Terraform on AWS | LangGraph on FastAPI, GitHub Actions, the git history as the change log |
| **Render alone** (`--no-setup`) | 3.5 s | 4.6 s | 3.1 s |
| **Create**: render, `make setup`, first commit through every hook | cold 80 s · warm 8.2 to 9.6 s | cold 130 s · warm 30 to 47 s | cold 75 s · warm 7.9 to 9.2 s |
| **`make check`**, warm | 22 to 24 s | 28 to 32 s | 19 to 20 s |
| **`make audit`**, warm | 0.4 s | 1.0 to 1.7 s | 0.4 s |
| **To green, cold caches** | 1.9 min | 2.9 min | 1.8 min |
| **To green, warm** (median) | 31 s | 67 s | 28 s |
| **Tests on day 0** | 33 Python tests at 96% coverage, and the eval replayed | The same, plus the web's lint, types and unit test | 33 Python tests at 96% coverage, and the eval replayed |
| **Files it writes** (lockfiles and vendored skills aside) | 87 files, 4,538 lines | 142 files, 6,869 lines | 91 files, 4,703 lines |
| **Pre-commit hooks** | 18 | 22 | 19 |
| **CI jobs** | none chosen | 6 | 3 |
| **Import contracts** | 6 | 6 | 6 |
| **Subagents** | 4 | 6, plus Impeccable's 5 | 4 |
| **Make targets** | 18 | 37 | 18 |
| **Tokens every Claude session loads** | ≈ 1,710 | ≈ 2,210 | ≈ 1,790 |

<details>
<summary><b>How it was measured, and the caveats</b></summary>

<br>

- **The machine:** an Apple M1 Pro (10 cores, 16 GB) on macOS 27.2, with Python 3.14.7 for the generator (each project installs its own 3.15.3), uv 0.14.0, Node 26.15.1 and Terraform 1.14.4, over a home internet connection.
- **Cold caches:** each preset's first run starts from a new, empty `HOME`, so uv, npm, pre-commit and the skills download everything, the way a first-time user starts. A cold run is mostly downloads (the quick start locks 123 Python packages, and uv fetches Python 3.15 itself) and building the hooks' environments, so it swings with the network: on the same day, one cold quick start took 520 s to create its project and the next 74 s; the one in this table took 80 s. **Warm:** three more runs on the same `HOME`; the table shows their range.
- **`make check`** is lint, formatting, types, the import contracts, the tests with coverage and the eval's replay, plus the web's lint, types and tests in the full stack. **`make audit`** checks the locked production dependencies for known vulnerabilities. The full stack's `make tf-validate` (offline, no credentials) also passed, in 25 s cold.
- **Tokens every session loads** is what `CLAUDE.md` pulls in (itself, `AGENTS.md` and `docs/HANDOFF.md`), counted as characters ÷ 4.
- **Rerun it:** `python3 bench/day0.py` (every preset, one cold and three warm runs), or `--presets quickstart --warm 1`. It prints the same table as Markdown.

</details>

### 3. The template tests itself

- **`--selftest`** renders 6 pack combinations that between them cover every pack and both CI providers, checks every palette and accent for contrast in light and dark, and checks that every pack writes a CI job for each provider. It runs in **0.4 seconds**.
- **CI on every pull request** ([`.github/workflows/ci.yml`](.github/workflows/ci.yml)) runs the selftest, then renders an ADK project with Next.js and a LangGraph API project and takes each through `make setup`, `make check` and `make audit`: what a new user runs on day 0. Beside it, ruff, actionlint and zizmor lint the template's own code and workflows, and CodeQL, dependency review and gitleaks check its security. All of them must pass before anything merges into `main`. A docs-only PR skips everything except CodeQL and gitleaks.
- **Each release is validated by hand** as well, from cold caches to the gates failing when they should: [docs/validation.md](docs/validation.md).

## How it compares

Four kinds of tools get compared with Supreme Lead:

- **Workflow frameworks** change how your coding agent works, with specs, plans, tasks, reviews and guards: [Superpowers](https://github.com/obra/superpowers), [Spec Kit](https://github.com/github/spec-kit), [OpenSpec](https://github.com/Fission-AI/OpenSpec), [gstack](https://github.com/garrytan/gstack), [ECC](https://github.com/affaan-m/ECC), the [BMAD Method](https://github.com/bmad-code-org/BMAD-METHOD), [Task Master](https://github.com/eyaltoledano/claude-task-master), [SuperClaude](https://github.com/SuperClaude-Org/SuperClaude_Framework) and [Ruflo](https://github.com/ruvnet/ruflo).
- **Project generators** write the code you start from: [Agents CLI](https://github.com/google/agents-cli), the [Full Stack FastAPI Template](https://github.com/fastapi/full-stack-fastapi-template), the [FastAPI LangGraph Agent Template](https://github.com/wassim249/fastapi-langgraph-agent-production-ready-template), [create-t3-app](https://github.com/t3-oss/create-t3-app) and [Cookiecutter Django](https://github.com/cookiecutter/cookiecutter-django).
- **Template tools** make projects from a template you write: [Cookiecutter](https://github.com/cookiecutter/cookiecutter), [Copier](https://github.com/copier-org/copier) and [cruft](https://github.com/cruft/cruft).
- **Agent frameworks** run your app's agents, or put them in front of users: ADK and LangGraph here, and elsewhere [Agno](https://github.com/agno-agi/agno), [Mastra](https://github.com/mastra-ai/mastra) and [CopilotKit](https://github.com/CopilotKit/CopilotKit).

Supreme Lead is a project generator, made to be worked in by a coding agent, so it pairs with the workflow frameworks. [Which to use with it, and which instead](#use-it-with-these-or-pick-one-instead), is below.

### What you get together, and nowhere else

Each piece below exists somewhere. As of 19 Dec 2026, going by each project's README, no other open-source starter gives you all of them in one project:

- **An AI-agent app on any model provider and any of three clouds.** Each model alias is one line in `.env`, through LiteLLM, and Terraform targets AWS, GCP or Azure. Agents CLI builds for Google Cloud, and the FastAPI LangGraph Agent Template uses OpenAI-compatible models with no Terraform.
- **The whole app, not just the agent:** a Next.js frontend with a contrast-checked design system beside the agent backend. Agents CLI and the LangGraph template are backends; the Full Stack FastAPI Template has a frontend and no AI.
- **Evals that run in CI with no API key,** replayed from recorded model replies, so every PR checks the agent.
- **Tracing on day 0, to any backend:** every agent run, model call and tool call is an OpenTelemetry span with its alias, tokens and cost, the same on ADK and LangGraph. `make up` runs Phoenix beside the app, and one line of `.env` sends traces to Langfuse or a cloud instead. No prompt or reply text, unless you turn it on.
- **Day-0 gates beyond lint and tests:** import contracts, a 400-line cap per file, 18 or more pre-commit hooks, and a dependency audit and an image scan with one list of accepted exceptions.
- **A coding-agent setup decided with you at setup:** working rules you keep, reword or switch off, subagents, path rules and a self-review, for about 1,700 to 2,200 tokens per session.
- **A Day-0 benchmark anyone can rerun:** `bench/day0.py`.

### Against the other project generators

| | Supreme Lead | [Agents CLI](https://github.com/google/agents-cli) | [Full Stack FastAPI Template](https://github.com/fastapi/full-stack-fastapi-template) | [FastAPI LangGraph Agent Template](https://github.com/wassim249/fastapi-langgraph-agent-production-ready-template) |
|---|---|---|---|---|
| **What it makes** | A full-stack AI-agent project, green on day 0 | Agent projects on Google Cloud, through skills and a CLI for your coding agent | A full-stack web app | An AI-agent backend |
| **Agent frameworks** | ADK or LangGraph, behind one runtime | ADK (Python and Go, more in preview); LangGraph and the Claude Agent SDK through extensions | None | LangGraph |
| **Models** | Any LiteLLM provider, per alias in `.env`, local Ollama included, with an opt-in fallback per alias | Gemini, through Google Cloud or AI Studio | None | OpenAI-compatible APIs, with fallback between models |
| **Cloud and infrastructure** | Terraform for AWS, GCP or Azure; Docker | Google Cloud (Agent Runtime, Cloud Run, GKE); CI/CD and staging and production by command | Docker Compose with Traefik; FastAPI Cloud | Docker Compose |
| **Frontend** | Next.js, HeroUI and a contrast-checked design system | – | React, Tailwind and shadcn/ui | – |
| **Evals** | A fact-checked example agent; evals replayed in CI with no key; two runs compared for a PR | The deepest: generated datasets, LLM-as-judge rubrics, failure clustering, prompt tuning | – | An eval framework with custom metrics |
| **Observability** | OpenTelemetry spans for every agent run, model call and tool call, to Phoenix in `make up` or any OTLP backend; every model call logged with its tokens, cost and latency | Cloud Trace | – | Langfuse, Prometheus and Grafana |
| **App features** | – | – | JWT auth, password recovery and email | JWT auth, rate limiting, long-term memory (mem0 and pgvector), migrations |
| **Day-0 gates** | Lint, types, tests with coverage, import contracts, a file cap, 18+ hooks, a dependency audit and an image scan | Ruff | Pytest, Playwright and GitHub Actions | – |
| **Coding-agent setup** | `CLAUDE.md`, `AGENTS.md`, subagents, path rules, working rules and a self-review | Skills for Claude Code, Codex and Antigravity | – | – |
| **Updating a project later** | `--update`: today's template merged in, on a branch to review | `scaffold upgrade` | – | – |
| **Licence** | Apache-2.0 | Apache-2.0 | MIT | MIT |

<sub>– : not in that project's README on 19 Dec 2026. Each project moves fast; corrections are welcome in an issue.</sub>

The others are ahead in places, and the roadmap says where we'll follow: Agents CLI's eval depth (generated datasets, failure clustering) and its upgrade command.

### With Superpowers and the workflow frameworks

[Superpowers](https://github.com/obra/superpowers) is the workflow framework many coding-agent users start with, so it's the natural pairing. **Superpowers changes how your agent works:** it brainstorms, plans, writes the test first and reviews. **Supreme Lead changes what your agent works in:** a real project whose gates, CI, agent core and guidelines exist before the first feature. Use both.

| | Superpowers | Supreme Lead |
|---|---|---|
| **What it is** | A development methodology: 15 composable skills the agent must follow | A project generator: the files, gates and agent core of a new project, green on day 0 |
| **The workflow it brings** | Brainstorm → plan → git worktree → a subagent per task → test-driven development → code review → finish the branch | 10 working rules, up to 6 subagents (architect, designer, UI and backend devs, QA, a read-only reviewer) and a self-review checklist |
| **Linters, type checkers, tests, coverage gates** | It runs a project's tests; setting them up isn't in its README | ✅ Ruff, Pyright (strict on `app/`), ESLint, Prettier; pytest with an 80% coverage gate, Vitest and Playwright |
| **Git hooks, CI, dependency updates** | Not in its README | ✅ 18 or more pre-commit hooks; GitHub Actions or Azure Pipelines; Dependabot or Renovate |
| **Security** | Not in its README | ✅ A dependency audit and an image scan, with one list of accepted exceptions |
| **AI agents in your app** | Not in its README | ✅ A LiteLLM model facade (any provider, models set in `.env`), ADK or LangGraph behind one runtime, a fact-checked example agent, evals that replay with no key |
| **Infrastructure** | Not in its README | ✅ Docker, and Terraform for AWS, GCP or Azure |
| **Coding agents** | 16, each with its own install | Claude Code first; any agent that reads `AGENTS.md` |
| **Published benchmarks** | None in its README; its release notes report behaviour tests | Above, with the script that reran them |
| **Licence** | MIT | Apache-2.0 |

<sub>Superpowers as its README and releases page described it on 19 Dec 2026 (v7.1.0). Corrections are welcome: open an issue.</sub>

> [!NOTE]
> **Better together.** Superpowers' worktree step "runs project setup" and "verifies a clean test baseline", and Supreme Lead hands it one on day 0: green `make check`, the hooks in place and the gates in CI. Its test-driven development then has a test runner, a coverage gate and import contracts to work against.

### Use it with these, or pick one instead

| | What it brings | With Supreme Lead, or instead? |
|---|---|---|
| [OpenSpec](https://github.com/Fission-AI/OpenSpec) | Specs before code: each change gets a proposal, requirements, a design and a task list | **With.** It settles what to build; your project's gates check how it's built |
| [Task Master](https://github.com/eyaltoledano/claude-task-master) | A task list your coding agent works through, over MCP or a CLI | **With.** Supreme Lead doesn't track tasks |
| [SuperClaude](https://github.com/SuperClaude-Org/SuperClaude_Framework) | 30 slash commands, 20 agents and 7 modes for Claude Code | **With,** but both bring subagents, so choose which set does the work |
| [Ruflo](https://github.com/ruvnet/ruflo) | An agent harness for Claude Code and Codex: 98 agents, hooks, memory and an MCP server | **With care.** Its `init` writes `.claude/` and `CLAUDE.md`, which your project already has: run it on a clean tree and review the diff |
| [CopilotKit](https://github.com/CopilotKit/CopilotKit) | Chat, generative UI and human-in-the-loop in front of an agent you've built | **With.** Supreme Lead's frontend has no chat page yet |
| [create-t3-app](https://github.com/t3-oss/create-t3-app) | A typesafe Next.js app, with your pick of tRPC, Tailwind CSS, Prisma or Drizzle, and NextAuth.js | **Instead,** for a TypeScript web app with no AI agents |
| [Cookiecutter Django](https://github.com/cookiecutter/cookiecutter-django) | A production-ready Django project: registration, Docker, optional Celery and Sentry, and 100% starting test coverage | **Instead,** when you want Django |
| [Mastra](https://github.com/mastra-ai/mastra) | A TypeScript framework for agents and workflows, with evals and observability built in | **Instead,** when your agents are in TypeScript: Supreme Lead's are in Python |
| [Agno](https://github.com/agno-agi/agno) | An agent platform: a Python SDK, a runtime and a control plane, with starters for Docker, Railway, AWS, GCP and Azure | **Instead,** to run your company's agents on one platform, not to ship an app with agents in it |
| [Cookiecutter](https://github.com/cookiecutter/cookiecutter), [Copier](https://github.com/copier-org/copier), [cruft](https://github.com/cruft/cruft) | Projects from a template you write; Copier and cruft also update them later | **Instead,** to write a template from scratch. Supreme Lead is one already written, with updates built in (`--update`), and [yours to fork](#make-it-your-organizations) |

<sub>From each project's README on 20 Dec 2026. The pairings follow from what each one does; we haven't tested them together. Corrections are welcome: open an issue.</sub>

## What you get

| | |
|---|---|
| 🧱 **Gates from day 0** | Linters, formatters and type checkers; tests and coverage gates; import boundaries and a 400-line cap per file; git hooks; VS Code settings that match the CLI |
| 🤖 **An agent core, not a TODO** | With ADK or LangGraph: a model facade over LiteLLM (`app/facades/llm.py`). Code asks for an alias, and each alias's model is one line in `.env` (`MODEL_WORKHORSE=anthropic/claude-opus-5-5`, or any provider LiteLLM supports, local Ollama included). An unset model or a missing key stops the app at startup, naming it, and every call is logged with its tokens, cost and latency, never its text. `app/agents/runtime` runs an agent spec with ADK or LangGraph behind the same `run(spec, text)` |
| 🧪 **Evals that run in CI with no key** | A fact-checked example agent with a 10-case eval, 3 of the cases adversarial. `make eval LIVE=1` records the replies; `make check` replays them |
| 🔐 **Security in the loop** | `make audit` checks the locked production dependencies and, with Docker, `make scan` scans the API image, in CI too, with one list of accepted exceptions (`security/audit-accepted.txt`); weekly dependency-update PRs |
| 🚢 **Ready to ship** | CI on GitHub Actions or Azure Pipelines; Docker; Terraform for AWS, GCP or Azure, with a static site behind a CDN and a public API; SemVer, with a CHANGELOG or the git history as the change log |
| 🎨 **A UI with a point of view** | Next.js 16 with HeroUI v3 and a house style in `web/ui/`; theme, density, tone and app shape decided at the start and written into `DESIGN.md`; colours checked for contrast in every theme |
| 🧭 **A Claude Code setup** | `CLAUDE.md`, `AGENTS.md`, up to 6 subagents, path rules, guidelines, `DESIGN.md` with a frontend, the self-review, and a guard that asks before destructive commands, for about 1,700 to 2,200 tokens loaded into each session |

## Reference

<details>
<summary><b>Start a new project, step by step</b></summary>

<br>

**You need:**
- Python 3.14 or later (`python3`) and [uv](https://docs.astral.sh/uv/), which installs the project's Python 3.15;
- Node 26 (`nvm use` reads `.nvmrc`), for a frontend or the skills;
- Docker, for `make up`;
- git, with your `user.name` and `user.email` set (the first commit needs them);
- Claude Code;
- your CI's CLI: `gh` for GitHub, or `az` with the `azure-devops` extension for Azure Pipelines.

**1. Create it.** Either way asks the same questions and shows the working rules (below) before anything is written.

- **With Claude Code (the usual way):** install the plugin (`/plugin install supreme-lead --marketplace Techcatchers/Supreme-Lead`) and run `/supreme-lead:new`, or open Claude Code in a clone of this repo and ask it to start a new project. Either way it reads the questions as JSON (`--questions`), asks you, shows the working rules for you to keep, change or add to, then runs the generator with your answers as flags.
- **In a terminal:**

  ```sh
  uvx supreme-lead new   # asks the project name first, then the rest
  ```

It asks the questions below, shows a summary and asks you to confirm. It then:
- writes `~/<project-name>`;
- runs `make setup`, which installs the dependencies, the design skill and the git hooks;
- makes the first commit on `main`. That one commit is made on `main`: everything after it arrives by PR.

**2. Check it.**

```sh
cd ~/<project-name>
make check      # lint, types, tests and coverage: green on an empty project
make audit      # known vulnerabilities in the locked production dependencies: none on a new project
make up         # the local stack; with a frontend, open http://localhost:3000
```

**3. Put it on a remote, and protect `main`.**
- **GitHub:** run `gh repo create <owner>/<name> --private --source . --push`. Then protect `main`: changes by PR only, green CI and one review, with merge commits allowed.
- **Azure DevOps:**
  - Create the repo, then `git remote add origin <url> && git push -u origin main`.
  - Create the pipeline from `azure-pipelines.yml`.
  - Add a branch policy on `main`: changes by PR only and one review. Add build validation too, or queue each PR's run by hand (`az pipelines run --branch <branch>`).

**4. Make it yours, on a branch.**
- Run `git switch -c feature/product-brief`, or use a git worktree so the main checkout stays on `main`.
- Fill in `PRODUCT.md`.
- With a UI, read `DESIGN.md`: its "Decided at project start" section and the core layout principles. Then name the creative direction with the `designer`.
- Read `docs/HANDOFF.md` for the next steps.
- Run `claude`. `CLAUDE.md`, `AGENTS.md`, the subagents, the rules and `docs/SELF_REVIEW.md` are ready.

**5. Ship the first change the way every change ships.**
1. Update `CHANGELOG.md` under Unreleased.
2. Commit (the hooks run) and push the branch.
3. Raise a PR and get its CI green: queue it by hand on Azure without build validation.
4. Merge it with a merge commit.

`docs/guidelines/versioning.md` has the rest.

**What it does:**
1. Asks for the **project name**, then the stack, the **look** (for Next.js) and **git**, and shows the **working rules** to keep, switch off, reword or add to.
2. Shows a summary and asks for confirmation.
3. Creates the project in **`~/<project-name>`**, then `git init -b main`.
4. Makes sure the required skills are available (see Skills).
5. Runs **`make setup`**: dependencies, the design skill and the git hooks.
6. Makes the **first commit**, `chore: project setup (…)`, listing the choices. It's the default, and the pre-commit hooks run on it.

After that, `cd ~/<project-name> && make check`, then `claude`.

**Non-interactive:**
- `--name "Acme" --yes` takes the defaults for the rest.
- `--out <dir>`, `--no-setup` and `--git commit|init|none` (`--no-git` is the same as `none`) override the steps above.
- `--accent '#7c3aed' --neutral slate --corners round --font inter` set the look.
- Every question has a flag (`--help`); `--questions` prints them all, with the working rules, as JSON.
- `--rules-off KEY,KEY`, `--rule-text KEY=TEXT` (repeatable) and `--rule TEXT` (repeatable) set the working rules.
- `--selftest` renders every combination and checks it.

</details>

<details>
<summary><b>The questions</b></summary>

<br>

Each question has a flag, so a run can be non-interactive (above).

| Question | Options | Default |
|---|---|---|
| Frontend | `nextjs`: a Next.js 16 **static export** (React 19, Tailwind 4, HeroUI v3, light theme) · `none` · `other` | `nextjs` |
| Backend | `fastapi` (Python 3.15, uv) · `none` · `other` | `fastapi` |
| AI agents (FastAPI only) | `adk` (Google ADK) · `langgraph` · `none` · `other`. Both frameworks come with the LiteLLM model facade (models set in `.env` as `MODEL_<ALIAS>`) and evals. | `adk` |
| Design skill (Next.js only) | `impeccable` (4.8.0, with hooks) · `none` | `impeccable` |
| Cloud | `aws` · `gcp` · `azure` · `none` · `other` (the cloud table below shows what each creates) | `aws` |
| IaC (if there's a cloud) | `terraform` · `none` · `other` | `terraform` |
| Docker | `yes`: an API image, and compose for local dev with `next dev` · `no`. It's forced on with Terraform. | `yes` |
| CI | `github` (GitHub Actions) · `azure` (Azure Pipelines) · `none`. Only the chosen provider's files are generated. Both pin uv, restore its download cache, and build the API image from it, then scan it. The python and web jobs end with the dependency audit. A docs-only change runs no checks, skipping them at job level so required checks still pass. | `github` |
| Change log | `yes`: keep `CHANGELOG.md`: curated release notes for users and customers who don't read commits, and CI makes every PR add its entry; it costs a step per PR, conflicts under Unreleased, and repeats the commits · `no`: the git history is the change log: nothing to keep in step, a commit-msg hook and CI check every commit is a Conventional Commit, and release notes come from `git log <last tag>..HEAD`; no curated notes, so it suits internal tools more than products with outside users | `yes` |

**The look (Next.js only)** goes into `web/design-system/tokens.css`, `DESIGN.md`, the layout's font and `ATTRIBUTIONS.md`:

| Question | Options | Default |
|---|---|---|
| Accent colour | Any `#rrggbb` | `#2563eb` |
| Neutral palette | `zinc` (cool) · `slate` (blue-grey) · `stone` (warm) · `neutral` | `zinc` |
| Corners | `soft` (0.5rem) · `sharp` (0.25rem) · `round` (0.75rem) | `soft` |
| Font | `geist` · `inter` · `manrope` · `dm-sans` (all SIL OFL, variable) | `geist` |

**The UI style (any UI)** goes into `DESIGN.md`'s "Decided at project start" section and the frontend rules, and the theme into the tokens:

| Question | Options | Default |
|---|---|---|
| Theme | `light` · `dark` · `both` (a toggle in `web/ui/`; the user's choice, else the OS, set before the first paint) | `light` |
| Density | `comfortable` (roomier rows and controls) · `compact` (data-heavy screens) | `comfortable` |
| Tone | `quiet` (one emphasis per row, muted chips) · `expressive` (bolder colour and type, more motion) | `quiet` |
| App shape | `app` (tables, forms, dashboards: adds the row-alignment e2e) · `site` (pages and reading) | `app` |

`design.py` derives the rest:
- the accent's hover shade and tint;
- the text colour on the accent (4.5:1);
- a focus ring of at least 3:1;
- neutral shades nudged until text reaches 4.5:1 and borders 3:1 on every surface.

A dark theme takes each palette's dark end, under the same guarantees: text at least 4.5:1, and borders and the focus ring at least 3:1, on every dark surface. `--selftest` checks both themes for every palette and accent.

It then asks for the region, the cloud account, the GitHub repo (with GitHub CI), the env-var prefix and **git**:
- `commit` (default): `git init`, then a first commit after setup;
- `init`: `git init` only;
- `none`.

If git has no identity, the commit is skipped and the script says so.

**Answering `other`** writes a proposed ADR (`docs/adr/000N-…`) and adds a HANDOFF task to set the choice up to the same standard. The answers, packs and skill locations are recorded in `.template.json`.

</details>

<details>
<summary><b>The working rules</b></summary>

<br>

The defaults every project starts with. Setup shows them, and each can be kept, switched off, reworded or joined by your own. The chosen ones become the project's `AGENTS.md` "Working rules" list, the one place they're written: the other docs point there.

| Key | The rule | Also set for it |
|---|---|---|
| `approve-commits` | Never commit, tag or push without the user's approval | Claude Code asks before `git commit`, `tag` and `push` |
| `no-attribution` | No AI attribution in commits or PRs | |
| `merge-commits` | PRs merge with a merge commit, never squash or rebase | |
| `keep-branches` | Never delete a branch, local or remote | Claude Code is denied branch deletes |
| `tidy-after-merge` | Once a branch merges, run `make tidy`: merged branches' worktrees go, and with Docker this project's stopped containers, untagged images and week-old build cache. Named volumes stay. | |
| `tagged-stash` | No bare `git stash` | Claude Code is denied a bare `git stash` |
| `check-commit` | Check `git log -1` after committing | |
| `subagent-models` | Every subagent names its model: Opus at most, never Fable or `inherit` | `make setup` sets the design skill's subagents to Opus |
| `vendor-neutral` | Keep the code vendor-neutral: no customer or third-party product names, real tenant URLs or real people's emails; your own branding is exempt | A pre-commit hook checks staged files against the untracked `.git/info/vendor-denylist` (no list, no check) |
| `guard-destructive` | Destructive commands ask first | A Claude Code hook (`.claude/hooks/guard.py`) asks you before force pushes, hard resets, recursive deletes outside the project, `terraform destroy`, dropping a table or a volume, and deleting cloud resources, and refuses to delete `/` or `~`. The selftest holds it to 104 commands. |

**Switched off,** a rule leaves no trace: its line, the docs that mention it and its settings go. **Reworded,** it becomes your own: the wording is yours, and what the template set for the old wording goes too (setup says what). The engineering rules (facades, the 400-line cap, tests, PRs to `main`) aren't on this list: the gates depend on them.

**Changing a default** for every new project is one entry in `rules.py`'s `RULES`, plus a CHANGELOG line.

</details>

<details>
<summary><b>The site is static; the API is public</b></summary>

<br>

There's no Next.js server anywhere. `next build` writes `web/out/`, and the CDN serves it. The CDN also routes `/api/*` to the API, so the browser stays same-origin and cookies work without CORS. The API is public, and the app's own auth is the boundary.

| Cloud | Site | API |
|---|---|---|
| AWS | S3 (private) + CloudFront with origin access control | App Runner, RDS, ECR |
| GCP | Cloud Storage + Cloud CDN behind an HTTPS load balancer. **Needs a domain** for the managed certificate. | Cloud Run, reachable only through the load balancer; Cloud SQL |
| Azure | Storage static website + Front Door Standard | Container Apps, PostgreSQL Flexible Server |

**Publishing:** `make publish-web` builds the site and uploads it. HTML gets `Cache-Control: no-cache`; the hashed `_next/static/*` files are cached.

**Local dev:** `make up`. Compose runs the API, Postgres and `next dev`, which proxies `/api/*` to the API.

</details>

<details>
<summary><b>What every project contains</b></summary>

<br>

**Root files:**

| File | When |
|---|---|
| `CLAUDE.md`, `AGENTS.md`, `PRODUCT.md`, `README.md`, `security/audit-accepted.txt` | Always |
| `CHANGELOG.md` | When the change log question is `yes` |
| `DESIGN.md` | Whenever there's a UI (Next.js or `other`) |
| `docs/SELF_REVIEW.md` | Always: the checklist run before every handover |

**Why they're at the root.** Claude Code would also read `.claude/CLAUDE.md`. But other coding agents read `AGENTS.md` at the root, and Impeccable reads `PRODUCT.md` and `DESIGN.md` there, so `CLAUDE.md` stays beside them.

**`.claude/` is committed:** agents, rules, `settings.json`, the destructive-command guard (`hooks/guard.py`), and any vendored skills with `skills-lock.json`. Only `settings.local.json`, `CLAUDE.local.md`, `worktrees/` and Impeccable's local install are gitignored.

**Subagents, by project type:**

| Agent | Next.js | `other` frontend | API only |
|---|---|---|---|
| `architect` (ADRs) | ✓ | ✓ | ✓ |
| `designer` (design artifacts, `DESIGN.md`) | ✓ | ✓ | |
| `ui-dev` (`web/`) | ✓ | (set up from the frontend ADR) | |
| `backend-dev` (`app/`) | with FastAPI | with FastAPI | ✓ |
| `qa-tester` | ✓ | ✓ | ✓ |
| `code-reviewer` (read-only) | ✓ | ✓ | ✓ |

**They're used when they pay** ([ADR 0004](docs/adr/0004-subagents-on-demand.md)). Each starts with an empty context and re-reads the code, so the main session builds and tests most changes itself. The reviewer reads every change with fresh eyes, the architect and the designer come before the code, and the developers and `qa-tester` take large, parallel or noisy work.

</details>

<details>
<summary><b>Skills</b></summary>

<br>

Projects have **no skills of their own**. Guidance lives in `.claude/rules/` and `docs/guidelines/`. Up to three third-party skills are used, each from your global install (`~/.claude/skills/`) if you have one, otherwise from a copy in the project. `web-design-guidelines` comes only with a frontend:

| Skill | Source | When there's no global copy |
|---|---|---|
| `security-audit` (Cloudflare) | `cloudflare/security-audit-skill`, MIT | `init_project.py` copies it into `.claude/skills/` with `skills@1.7.6`. It's committed and recorded in `skills-lock.json`. |
| `web-design-guidelines` (Vercel's Web Interface Guidelines) | `vercel-labs/agent-skills`, MIT | The same |
| `impeccable` (when chosen) | `pbakaus/impeccable` 4.8.0, Apache-2.0 | `make setup` installs a project copy. It isn't committed, because of a 17 MB engine. |

The subagents preload these skills:
- `code-reviewer`: `security-audit` and `web-design-guidelines`;
- `ui-dev` and `designer`: `web-design-guidelines` and Impeccable.

</details>

<details>
<summary><b>How it's built</b></summary>

<br>

![How the generator is built: ask.py, rules.py, design.py, base/ and the packs feed init_project.py, which makes your new project; selftest.py renders combinations of the answers and checks them](docs/images/how-its-built.svg)

```
base/                     always copied (docs, Claude setup, Makefile, hooks, CI, VS Code)
packs/<pack>/files/       copied when the pack is chosen
packs/<pack>/when-<flag>/ copied only when another choice is also set (docker/when-backend,
                          frontend-nextjs/when-theme=both, when-shape=app, agents-common/when-ci=github)
init_project.py           generation; ask.py: the questions (prompts, or --questions JSON); rules.py: the working rules
packs/<pack>/fragments/   merged into base files:
                            gitignore, env.example          → appended
                            precommit.yaml                  → inserted at "# @@PRECOMMIT_REPOS@@"
                            ci-github.yaml, ci-azure.yaml   → the chosen provider's, inserted at "# @@CI_JOBS@@"
                            vscode-*.json, claude-settings.json → deep-merged
bench/day0.py             the Day-0 benchmark above
```

**Packs:**

| Area | Packs |
|---|---|
| Frontend and backend | `frontend-nextjs`, `backend-fastapi` |
| Agents | `agents-common`: LiteLLM, `config/models.yaml` and evals. ADK or LangGraph is chosen by flags in `pyproject.toml` and the agent guideline. |
| Design | `design-impeccable` |
| Containers | `docker` |
| CI | `ci-github`, `ci-azure` |
| Change log | `changelog`: `CHANGELOG.md`; the docs, PR templates and CI switch on the `changelog` flag |
| Infrastructure | `iac-terraform`, then `iac-terraform-aws`, `-gcp` or `-azure` |

**Make targets:** each pack adds a `make/<pack>.mk` that appends to `SETUP`, `LINT`, `FMT`, `TYPECHECK`, `TEST`, `AUDIT` and `TIDY`.

**Markup inside template files:**

| Markup | What it does |
|---|---|
| `@@PROJECT_NAME@@`, `@@PROJECT_SLUG@@`, `@@ENV_PREFIX@@`, `@@REGION@@`, `@@CLOUD@@`, `@@CLOUD_ACCOUNT@@`, `@@GITHUB_REPO@@`, `@@DATE@@` and more | Tokens |
| `@@IF flag@@` … `@@ENDIF@@` | A block on its own lines. It can be nested. |
| `@@IF flag@@…@@ENDIF_INLINE@@` | Inline, on one line only. |

Flags are a choice key (`frontend`) or key=value (`agents=adk`, `cloud=gcp`, `ci=azure`), plus `docker` and `changelog` (yes/no questions), `ui` (any frontend), the style (`theme=both`, `density=compact`, `tone=quiet`, `shape=app`), and `rule-<key>` for each working rule kept as worded (`rule-approve-commits`). `@@WORKING_RULES@@` is the chosen list. A leading `!` negates one. Inline markup can't nest: write two inline blocks side by side instead.

</details>

<details>
<summary><b>Notes</b></summary>

<br>

- **Use Node 26 (`.nvmrc`).** A lockfile written by another npm version can fail `npm ci` in the Node 26 dev image. If it does, re-lock with Node 26.
- **`make audit` checks production dependencies only:** `uv.lock` without the dev group, and npm's at high and above. A full `npm audit`, dev packages included, was clean too on 6 Dec.
- **A known vulnerability you can't fix yet:** add its ID to `security/audit-accepted.txt`, with why and what fixes it. Anything not listed fails the audit.
- **GCP org policy:** public access needs `allUsers` grants. Domain-restricted sharing blocks them, so ask for a project exception.
- **Versions** were checked on 7 Nov 2026. Bump them in a dedicated PR.

</details>

## Roadmap

- [x] An agent core that runs: the model facade, ADK and LangGraph behind one runtime, a fact-checked example agent ([ADR 0001](docs/adr/0001-open-source-agent-starter.md))
- [x] Evals that replay in CI with no key
- [x] A dependency audit, an image scan and one list of accepted exceptions ([ADR 0003](docs/adr/0003-image-scan-and-accepted-vulnerabilities.md))
- [x] A change log or the git history, chosen at setup ([ADR 0002](docs/adr/0002-optional-changelog.md))
- [x] Tracing: OpenTelemetry spans for every agent run, model call and tool call, with Phoenix in `make up` and Langfuse one `.env` line away ([ADR 0005](docs/adr/0005-tracing-opentelemetry-phoenix.md))
- [x] A fallback per model alias, opt-in and logged, and `make eval-compare` for two eval runs
- [x] Install in one line: `uvx supreme-lead new`, from PyPI, or the Claude Code plugin's `/supreme-lead:new`. `uvx --from git+…/Supreme-Lead supreme-lead new` runs what's on `main`
- [x] **`--update <project>`:** a months-old project brought up to today's template on a `chore/template-<version>` branch to review: the template's changes merged in, the project's kept, a clash a conflict (ADR 0001, D11)
- [ ] A provider question at setup, filling `.env.example` with that provider's model IDs and key names (ADR 0001, D4)
- [ ] A budget on what every session loads, once a real project's `HANDOFF.md` shows the need (ADR 0001, D8)
- [ ] **Eval tooling:** generate a dataset to start from
- [ ] **Behaviour tests for the working rules:** how often the agent in a generated project keeps each one, published with every release
- [ ] **An auth pack:** sign-in, sessions and password recovery

Want something else? [Open an issue](https://github.com/Techcatchers/Supreme-Lead/issues), or send a pack.

## Contributing and security

**[Fork it](https://github.com/Techcatchers/Supreme-Lead/fork)**, whether you'll send a change back or keep a copy with your organization's standards ([how](#make-it-your-organizations)). A fork is where every PR starts, and the way a team makes Supreme Lead its own. If it saves you a setup, a ⭐ helps other people find it.

Adding a pack, and what every change needs before its PR, is in [CONTRIBUTING.md](CONTRIBUTING.md); a coding agent reads [AGENTS.md](AGENTS.md). Report a vulnerability privately, never in a public issue: [SECURITY.md](SECURITY.md).

## Author

Built and maintained by [Rishabh Agrawal](https://techcatchers.github.io/), a senior backend and applied AI engineer. You'll find my other projects and articles in [my portfolio](https://techcatchers.github.io/).

## Licence

Apache-2.0: see [`LICENSE`](LICENSE) and [`NOTICE`](NOTICE). The skills a project fetches keep their own licences (the Skills table above).

<div align="center">

**If Supreme Lead saved your agent a day, a ⭐ helps the next team find it.**

</div>
