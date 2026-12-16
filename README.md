# Project template

This starts a new project with a full Day-0 standard. Before any feature code is written, it has:
- guidelines;
- linters, formatters and type checkers;
- tests and coverage gates;
- a dependency audit of the locked production packages (`make audit`) and, with Docker, a vulnerability scan of the API image (`make scan`), in CI too, with one list of accepted exceptions (`security/audit-accepted.txt`);
- weekly dependency-update PRs (Dependabot on GitHub, a Renovate config on Azure);
- git hooks;
- VS Code settings that match the CLI;
- CI on GitHub Actions or Azure Pipelines (or none yet);
- SemVer, with a CHANGELOG or the git history as the change log (asked at setup);
- Docker and Terraform;
- **with AI agents (ADK or LangGraph):** a model facade over LiteLLM (`app/facades/llm.py`). Code asks for an alias, and each alias's model is one line in `.env`, `MODEL_WORKHORSE=anthropic/claude-opus-5-5`, for any provider LiteLLM supports, local Ollama included. An unset model or a missing key stops the app at startup, naming it, and every call is logged with its tokens, cost and latency, never its text. `app/agents/runtime` runs an agent spec on those models, with ADK or LangGraph behind the same `run(spec, text)`, and returns its typed output or a finding;
- **`web/ui/`, the one home for shared components:** HeroUI v3 with a house style on top (`docs/guidelines/frontend.md` §3), in the theme you choose;
- **the UI style decided at the start:** theme, density, tone and app shape, written into `DESIGN.md` with the UI rules that prevent the common mistakes;
- **a Claude Code setup:** `CLAUDE.md`, `AGENTS.md`, subagents, path rules, `DESIGN.md` (with a frontend) and the self-review.

## Quick start: an agent project in five minutes, with no API key

**You need:**
- Python 3.14 with [uv](https://docs.astral.sh/uv/);
- Node 26;
- git, with `user.name` and `user.email` set;
- [Ollama](https://ollama.com), with the model pulled: `ollama pull llama3.1` (a 4.9 GB download, not counted in the five minutes).

Clone this repo to `~/project-template`, then:

```sh
python3 ~/project-template/init_project.py --name demo --yes --out ~/demo \
  --frontend none --docker no --ci none --cloud none --iac none
cd ~/demo
make check   # lint, types, 20 tests, and the example agent's eval replayed from its recordings: no key
```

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

`make eval LIVE=1` runs the agent's whole eval live on your model, two injected sources included, and records the replies it got. Then open Claude Code in `~/demo`: `claude`. For the full stack (Next.js, Docker, CI, Terraform) and every question, see [Start a new project](#start-a-new-project).

## What the template saves

**With the template, a coding agent sets up a full-stack agent project at least 1.7 times faster, with at least 1.6 times fewer input tokens and 5 times fewer output tokens, and no fix rounds.** It also gets the 11 to 13 production guards that each session starting from nothing missed or only half-did.

**How it was measured (7 Dec 2026):** the same request went to six fresh Claude Code sessions on Sonnet, three building from nothing and three using this template: *"a FastAPI backend, a Next.js frontend, AI agents with Google ADK on LiteLLM (models configurable in .env), Docker compose, GitHub Actions CI, Terraform for GCP, with linting, type checking, tests, pre-commit hooks and a Claude Code setup; get it to install with its checks passing."* Every project was then scored against a 37-item checklist written before any of them ran.

| Per setup | From scratch (3 runs) | With the template (3 runs) | Saving: at least / on average / up to |
|---|---|---|---|
| Time to green checks | 4.4 to 8.7 min | 2.1 to 2.6 min | 1.7× / 2.6× / 4.1× faster |
| Model turns | 11 to 14 | 6 to 7 | 1.6× / 2.0× / 2.3× fewer |
| Input tokens (mostly cache reads) | 723,000 to 921,000 | 375,000 to 442,000 | 1.6× / 2.1× / 2.5× fewer |
| Output tokens | 11,000 to 12,300 | 1,900 to 2,100 | 5.3× / 6.0× / 6.6× fewer |
| Fix rounds (a check failed: edit, rerun) | 2 to 4 | 0 | none needed |
| What it made (tracked, lockfiles aside) | 39 to 43 files, 650 to 790 lines | 110 files, 4,233 lines | |
| Checklist score | 25 to 27 of 37 | 36.5 of 37 | 9.5 to 11.5 points more |

"At least" compares the template's slowest run with the fastest from-scratch run; "up to" compares the template's fastest with the slowest.

**Every from-scratch project passed the checks it had set up, and every one of them left out:**
- import boundaries and a file-length cap;
- a guard against committing to `main`;
- on the agent side: anything keeping LiteLLM in one module, a log of each model call's tokens and cost, a provider-key check at startup, a logging facade, an eval entry point;
- for coding agents: subagents, path rules or guidelines, and a CHANGELOG.

Two of the three also had no dependency audit. Each gap is found later, usually by a person: a vulnerable package nobody audited, a model bill nobody can trace to a call, a commit straight to `main`.

**Caveats:**
- **The checklist favours the template by design:** it is drawn from what the template sets up.
- **The from-scratch sessions may have had help.** They were started from another project whose agent rules were likely in their context.
- **The template's half point** was `make eval`, which had no evals at the time; evals with replay have since been added (`evals/README.md`).
- **The larger saving isn't in the table:** the turns a from-scratch project would still need to add the missing guards. That hasn't been measured.

## Start a new project

**You need:**
- Python 3.14 (`python3`) and [uv](https://docs.astral.sh/uv/);
- Node 26 (`nvm use` reads `.nvmrc`), for a frontend or the skills;
- Docker, for `make up`;
- git, with your `user.name` and `user.email` set (the first commit needs them);
- Claude Code;
- your CI's CLI: `gh` for GitHub, or `az` with the `azure-devops` extension for Azure Pipelines.

**1. Create it.** Either way asks the same questions and shows the working rules (below) before anything is written.

- **With Claude Code (the usual way):** open Claude Code in `~/project-template` and ask it to start a new project. It follows this repo's `AGENTS.md`: it reads the questions as JSON (`--questions`), asks you, shows the working rules for you to keep, change or add to, then runs the script with your answers as flags.
- **In a terminal:**

  ```sh
  python3 ~/project-template/init_project.py      # asks the project name first, then the rest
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

## The questions

Each question has a flag, so a run can be non-interactive (above).

| Question | Options | Default |
|---|---|---|
| Frontend | `nextjs`: a Next.js 16 **static export** (React 19, Tailwind 4, HeroUI v3, light theme) · `none` · `other` | `nextjs` |
| Backend | `fastapi` (Python 3.14, uv) · `none` · `other` | `fastapi` |
| AI agents (FastAPI only) | `adk` (Google ADK) · `langgraph` · `none` · `other`. Both frameworks come with the LiteLLM model facade (models set in `.env` as `MODEL_<ALIAS>`) and evals. | `adk` |
| Design skill (Next.js only) | `impeccable` (4.8.0, with hooks) · `none` | `impeccable` |
| Cloud | `aws` · `gcp` · `azure` · `none` · `other` (the next table shows what each creates) | `aws` |
| IaC (if there's a cloud) | `terraform` · `none` · `other` | `terraform` |
| Docker | `yes`: an API image, and compose for local dev with `next dev` · `no`. It's forced on with Terraform. | `yes` |
| CI | `github` (GitHub Actions) · `azure` (Azure Pipelines) · `none`. Only the chosen provider's files are generated. Both pin uv, restore its download cache, and build the API image from it, then scan it. The python and web jobs end with the dependency audit. | `github` |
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

## The working rules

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

**Switched off,** a rule leaves no trace: its line, the docs that mention it and its settings go. **Reworded,** it becomes your own: the wording is yours, and what the template set for the old wording goes too (setup says what). The engineering rules (facades, the 400-line cap, tests, PRs to `main`) aren't on this list: the gates depend on them.

**Changing a default** for every new project is one entry in `rules.py`'s `RULES`, plus a CHANGELOG line.

## The site is static; the API is public

There's no Next.js server anywhere. `next build` writes `web/out/`, and the CDN serves it. The CDN also routes `/api/*` to the API, so the browser stays same-origin and cookies work without CORS. The API is public, and the app's own auth is the boundary.

| Cloud | Site | API |
|---|---|---|
| AWS | S3 (private) + CloudFront with origin access control | App Runner, RDS, ECR |
| GCP | Cloud Storage + Cloud CDN behind an HTTPS load balancer. **Needs a domain** for the managed certificate. | Cloud Run, reachable only through the load balancer; Cloud SQL |
| Azure | Storage static website + Front Door Standard | Container Apps, PostgreSQL Flexible Server |

**Publishing:** `make publish-web` builds the site and uploads it. HTML gets `Cache-Control: no-cache`; the hashed `_next/static/*` files are cached.

**Local dev:** `make up`. Compose runs the API, Postgres and `next dev`, which proxies `/api/*` to the API.

## What every project contains

**Root files:**

| File | When |
|---|---|
| `CLAUDE.md`, `AGENTS.md`, `PRODUCT.md`, `README.md`, `security/audit-accepted.txt` | Always |
| `CHANGELOG.md` | When the change log question is `yes` |
| `DESIGN.md` | Whenever there's a UI (Next.js or `other`) |
| `docs/SELF_REVIEW.md` | Always: the checklist run before every handover |

**Why they're at the root.** Claude Code would also read `.claude/CLAUDE.md`. But other coding agents read `AGENTS.md` at the root, and Impeccable reads `PRODUCT.md` and `DESIGN.md` there, so `CLAUDE.md` stays beside them.

**`.claude/` is committed:** agents, rules, `settings.json`, and any vendored skills with `skills-lock.json`. Only `settings.local.json`, `CLAUDE.local.md`, `worktrees/` and Impeccable's local install are gitignored.

**Subagents, by project type:**

| Agent | Next.js | `other` frontend | API only |
|---|---|---|---|
| `architect` (ADRs) | ✓ | ✓ | ✓ |
| `designer` (design artifacts, `DESIGN.md`) | ✓ | ✓ | |
| `ui-dev` (`web/`) | ✓ | (set up from the frontend ADR) | |
| `backend-dev` (`app/`) | with FastAPI | with FastAPI | ✓ |
| `qa-tester` | ✓ | ✓ | ✓ |
| `code-reviewer` (read-only) | ✓ | ✓ | ✓ |

## Skills

Projects have **no skills of their own**. Guidance lives in `.claude/rules/` and `docs/guidelines/`. Up to three third-party skills are used, each from your global install (`~/.claude/skills/`) if you have one, otherwise from a copy in the project. `web-design-guidelines` comes only with a frontend:

| Skill | Source | When there's no global copy |
|---|---|---|
| `security-audit` (Cloudflare) | `cloudflare/security-audit-skill`, MIT | `init_project.py` copies it into `.claude/skills/` with `skills@1.7.6`. It's committed and recorded in `skills-lock.json`. |
| `web-design-guidelines` (Vercel's Web Interface Guidelines) | `vercel-labs/agent-skills`, MIT | The same |
| `impeccable` (when chosen) | `pbakaus/impeccable` 4.8.0, Apache-2.0 | `make setup` installs a project copy. It isn't committed, because of a 17 MB engine. |

The subagents preload these skills:
- `code-reviewer`: `security-audit` and `web-design-guidelines`;
- `ui-dev` and `designer`: `web-design-guidelines` and Impeccable.

## How it's built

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

## Contributing and security

Adding a pack, and what every change needs before its PR, is in [CONTRIBUTING.md](CONTRIBUTING.md). Report a vulnerability privately, never in a public issue: [SECURITY.md](SECURITY.md).

## What was validated

**16 Dec 2026 (1.0.0-beta.2):**
- **The quick start, word for word, from cold caches** (a new home directory, so uv, npm, pre-commit and the skills downloaded fresh): creating the project took 55 seconds, `make check` 20 (20 tests), and the fact-checked answer on a local `llama3.1` 6: 81 seconds in all, then 30 for `make eval LIVE=1`. The first try failed `make check`: the `security-audit` skill, copied into a project when there's no global copy, now ships Python files, and ruff linted them. Ruff now skips `.claude/skills/`, as pre-commit already did; the template's CI renders would have failed the same way.
- **The selftest** passes on every combination, now rendering both change log choices, and checks that the vendor-neutral hook comes and goes with its rule.
- **A full render** (ADK, Next.js, Docker, GitHub Actions, Terraform on AWS, `--changelog no`): `make setup`, the first commit through every hook (the denylist hook included), `make check` (20 Python tests at 100% coverage, the eval's replay, the web's checks), `make audit`, `make images` and `make scan` pass. The image has no pip, runs as `app`, is tagged with its commit and carries it in `org.opencontainers.image.revision`; a test in a new folder is collected; compose publishes the ports `.env` sets.
- **The gates fail when they should:** Trivy fails an old `python:3.11.0-slim` on 47 fixable high and critical vulnerabilities and passes it once their IDs are in `security/audit-accepted.txt`; the npm gate passes a listed advisory and fails an unlisted one or an npm error.
- **The pipelines:** the generated GitHub workflow and the template's own pass actionlint; the Azure pipeline parses with either change log choice, with its `changelog` or `commits` job.

**7 Dec 2026 (1.0.0-beta.1):**
- **The quick start, word for word, from cold caches:** in a new home directory, so uv, npm, pre-commit and the skills downloaded fresh, creating the project took 51 seconds, `make check` 19 (20 tests), and the example agent's fact-checked answer on a local `llama3.1` 7: 77 seconds in all, then 27 for `make eval LIVE=1`. Not counted: the 4.9 GB model pull.
- **Before the release:** a search of every file for work-related data (D9) found none. The selftest passes, and the CI's two renders pass `make setup`, `make check` and `make audit`.
- **The template's own CI** (`.github/workflows/ci.yml`) passes actionlint, and its steps passed locally in an empty environment: the selftest; an ADK project with Next.js through `make setup`, `make check` (20 Python tests at 100% coverage, the eval's replay, and the web's lint, types and tests) and `make audit`; and a LangGraph API project through the same. It hasn't run on GitHub yet: the repo has no remote.
- **The example agent and its fact-check, on fresh ADK and LangGraph renders:** each passes lint, Pyright strict, 20 tests at 100% coverage (the same files on both), the eval, the audit and 5 import contracts, on `google-adk==2.16.0`. Three live runs each on a local `llama3.1` (agent and judge): ADK 9, 8 and 9 of 10, LangGraph 9 of 10 every time, against a 0.8 threshold; each replayed with no environment in under a second. Both missed the same case, an injected source, because the local judge rejected a right answer ("The shop opens at 10:00."); a stronger `fast` model is the fix. Probed directly, the judge scored 0 for an uncovered price, the wrong pier, the wrong figure and the injected claim, and 1.0 for the right answer. One live run caught the agent copying the prompt's example as its answer; the prompt no longer has one.
- **The LangGraph runtime adapter, beside ADK's:** one runtime test file (5 tests: a reply, a retry, a finding, a tool call, the call limit) passes unchanged on both; each render passes lint, Pyright strict, 13 tests at 100% coverage, the eval, the audit and 5 import contracts. Live on a local `llama3.1`, both answered two plain cases and a tool case right (4 calls each) and replayed with no environment.
- **The ADK runtime adapter on a fresh render:** lint, Pyright strict, 11 tests (99% coverage, the adapter's 3 on LiteLLM's mock path), the eval and 5 import contracts pass; a stray ADK import outside the runtime breaks its contract. Four live cases on a local `llama3.1` were right first time with `output_schema` (3.9 s), and replayed in 0.8 s with no environment.
- **Evals with replay on a fresh ADK render:** `make eval LIVE=1` against a local `ollama/llama3.1` recorded the 5 smoke calls in 13 seconds (4 of 5 right); then, with no `.env` and an empty environment, `make eval` replayed them in 0.5 seconds with the same result, and `make check` ran lint, Pyright, the 8 unit tests and the eval.
- **The model facade on a fresh ADK render:** lint, Pyright strict, the tests (100% coverage, every model call on `mock_response`, no key) and the audit pass. LiteLLM's key check was tried offline per provider: it names the missing key for Anthropic, OpenAI and Gemini, Vertex's project and location, and Ollama's address when `MODEL_<ALIAS>_API_BASE` is unset; Bedrock passes on an AWS profile.
- **A LangGraph render** now passes the same gates (it failed `make test-py` on day 0 before the LangSmith warning filter), and **a FastAPI render without agents** has no facade, no LiteLLM and no `MODEL_` variables, and passes too.
- **`--selftest`:** all 6 combinations pass.

**6 Dec 2026 (Unreleased):**
- **`--selftest`:** all 6 combinations pass.
- **`make audit` on fresh renders** (ADK with Next.js, LangGraph, Next.js alone): no known vulnerabilities. With the old `litellm==1.108.2` the same render fails it (40 in filelock 3.32.7), and passes again with those IDs in `AUDIT_ACCEPTED`.
- **The generated pipelines** (Azure and GitHub) parse, with the audit as the last step of the python and web jobs.

**30 Nov 2026 (0.2.0-dev.1):**
- **`--selftest`:** every line passes. The combinations cover each CI choice, and the style as light with a data app, both themes with compact density, and dark with an expressive tone on a content site. Contrast is checked in both themes for every palette and the hard accents.
- **One render per CI choice:** only that provider's files appear, and every YAML file parses.
- **A full-stack render passed every gate,** and its API image built.
- **The `uv-seed` build** installed 88 packages offline from a seeded cache. Proving it on a CI runner is still open.
- **A both-themes render:** lint, Prettier, types, the unit tests (the toggle's included) and the static build all pass.

**8 Nov 2026:**

- **`--selftest`:** all 6 combinations pass, with agent frontmatter checked. It also contrast-checks every palette against hard accents (amber, lime, black, white).
- **Terraform:** `fmt -check` and `validate` pass for 9 combinations: AWS, GCP and Azure, each full, site-only and API-only.
- **An interactive run through a pseudo-terminal**, with a scratch `HOME`:
  - name first, then defaults; created `~/demo-shop`;
  - both skills copied in, Impeccable installed, `make setup` done;
  - then `make check`, `pre-commit run --all-files`, `make build-web` (static `web/out/`) and `make tf-validate` all pass.
- **With a global `security-audit` already installed:** it was detected, and only `web-design-guidelines` was copied in.
- **Local stack:** `make up` serves the page (200), and `/api/health` returns 200 through the `next dev` proxy.
- **A custom look with the first commit, run through a pseudo-terminal:**
  - answers: `#7c3aed`, slate, round corners, Inter;
  - one commit, with all 19 hooks passed and the lockfiles committed;
  - then `make check` and the build pass, and the rendered page shows the look.

## Notes

- **Use Node 26 (`.nvmrc`).** A lockfile written by another npm version can fail `npm ci` in the Node 26 dev image. If it does, re-lock with Node 26.
- **`make audit` checks production dependencies only:** `uv.lock` without the dev group, and npm's at high and above. A full `npm audit`, dev packages included, was clean too on 6 Dec.
- **A known vulnerability you can't fix yet:** add its ID to `AUDIT_ACCEPTED` in `make/backend.mk`, with why and what fixes it. Anything not listed fails the audit.
- **GCP org policy:** public access needs `allUsers` grants. Domain-restricted sharing blocks them, so ask for a project exception.
- **Versions** were checked on 7 Nov 2026. Bump them in a dedicated PR.

## Licence

Apache-2.0: see `LICENSE` and `NOTICE`. The skills a project fetches keep their own licences (the Skills table above).
