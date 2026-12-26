# Changelog: Supreme Lead

Every notable change to the template goes here. The format follows [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/); versions follow [Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html): `0.x.y-dev.N` → `1.0.0-beta.N` → `1.0.0-rc.N` → `1.0.0`. `TEMPLATE_VERSION` in `init_project.py` matches the latest entry and is written into each project's `.template.json`.

## [Unreleased]

### Changed
- **The README compares more tools, and says when another one fits better:** OpenSpec, Task Master, SuperClaude, Ruflo, CopilotKit, create-t3-app, Cookiecutter Django, Mastra, Agno, Cookiecutter, Copier and cruft, each from its own README, as something to use with Supreme Lead or instead of it.
- **The README has an Author section,** with a link to the author's portfolio.

### Fixed
- **Moving a code file into `docs/` runs its checks.** CI saw only the file's new path and took the move for a docs-only change, so code that still used the file wasn't tested. This repo's CI and both of a project's, GitHub Actions and Azure Pipelines, now count both paths.
- **A failed call's trace no longer holds the error's text,** which can quote the prompt, the reply or a tool's input, a customer's details included. A failed span keeps the error's type, on ADK's own spans too, and a finding goes on its run by its kind, such as `output_unfit`. The whole message still reaches your code. `OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT=true` puts the text back, for debugging on your own machine.

## [1.0.1] - 2026-12-20

### Fixed
- **The README's two diagrams show on PyPI.** They were Mermaid, which GitHub draws and PyPI shows as code. They're now images, in `docs/images/`, with a text description for screen readers, and the package's copy of the README links them at its own version. Generated projects don't change.

## [1.0.0] - 2026-12-20

The first stable release, and the first public one: a Day-0 project that is green from its first commit, kept up to date afterwards.
- **Install:** in one line, with no clone, through `uvx` or the Claude Code plugin.
- **Agents:** they trace to Phoenix or any OpenTelemetry backend, and each model alias can have an opt-in fallback.
- **Projects keep up:** `--update` brings an existing project up to today's template, as a branch to review.
- **CI** runs only what a change touches.
- **Dependencies:** every pinned dependency is at its latest release, with base images pinned by digest.


### Added
- **A `commit-msg` hook** when the git history is the change log (`--changelog no`): a subject that isn't a Conventional Commit fails as you commit, not first in CI.
- **A backend rule for uploads:** the client uploads straight to object storage on a presigned URL. When the server must parse a file before saving it, the copy it writes to disk is deleted in `finally` (or lives in a `TemporaryDirectory`), with a test after a good and a bad request. A production API leaked one temp file per parsed upload until its disk filled.
- **`bench/day0.py`, the Day-0 benchmark:** it times a new project from `init_project.py` to green `make check` and `make audit`, per preset, from a new empty HOME (cold caches) and then warm, and counts what it made: files, lines, tests, hooks, CI jobs, import contracts, subagents and the tokens each session loads. The README's Day-0 table comes from it.
- **The template repo's own guards, required before anything merges into `main`:** `lint.yml` (ruff lint and format on the scripts beside `init_project.py`, set in `ruff.toml`; actionlint and zizmor on the workflows) and `security.yml` (CodeQL on the Python and the workflows, dependency review, gitleaks on every commit), beside `ci.yml`. Also an OpenSSF Scorecard workflow and badge, Dependabot for the workflows' actions with a week's cooldown, every action pinned by commit SHA, and CODEOWNERS, a PR template, issue forms and the Contributor Covenant 2.1.
- **A destructive-command guard, as the working rule `guard-destructive`:** a Claude Code hook (`.claude/hooks/guard.py`, standard library, Python 3.9 or later) checks every command in a Bash call, including those after `&&` or `|`, inside `sh -c`, and behind `sudo`, `xargs` or `uv run`. It asks before force pushes, hard resets, recursive deletes outside the project, `terraform destroy`, dropping a table or a volume, and deleting cloud resources, and it refuses to delete `/` or `~`, to write to a disk, or to run a fork bomb. Heredoc bodies and quoted arguments aren't commands, so commit messages don't trigger it. The selftest checks 104 commands (12 refused, 51 asked, 41 let through), and switching the rule off removes the hook and its file.
- **Tracing with OpenTelemetry, and Phoenix in the local stack** (ADR 0005), for projects with agents.
  - **The facade:** `app/facades/tracing.py` makes each agent run, model call and tool call a span, named by the GenAI conventions with OpenInference's kinds. Each carries the alias, tokens, cost and the run's outcome, and the spans are the same on ADK and LangGraph.
  - **The backend is configuration:** spans go to any OTLP backend named by `OTEL_EXPORTER_OTLP_ENDPOINT` (and `_HEADERS` for a key). Unset, tracing is off.
  - **Phoenix in `make up`:** `make up` runs Phoenix 23.2.0 (nonroot, auth off, on 127.0.0.1 only) and points the api at it. The evals trace too, so `make eval` shows runs in Phoenix with no API key.
  - **No text by default:** spans hold no prompt, reply or tool text unless `OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT=true`. ADK, which records text by default, gets a `TelemetryConfig` on every run.
  - **Langfuse** is documented in `.env.example` as an endpoint and a key.
  - **Guarded and tested:** an import contract keeps `opentelemetry` in the facade, and 7 tests cover the spans.
  - **Verified:** an ADK project and a LangGraph project pass `make check` and `make audit`; with Docker, `make up` brings Phoenix up and the evals' 50 spans arrived under the project's name.
- **A fallback per model alias, opt-in and never silent.**
  - **How:** `MODEL_<ALIAS>_FALLBACK` in `.env` names a model that a call goes to when the alias's model fails after its retries, through LiteLLM's router. An alias with none set has none, as before.
  - **Visible:** startup checks the fallback's key and logs it (`llm.ready`). Each fallback call is a warning (`llm.fallback`), its `llm.call` names the model that answered, and its span has `app.llm.fallback`.
- **`make eval-compare`:** each eval's last two runs side by side, as Markdown for a PR.
  - **What it shows:** pass rates, regressions and fixes by case, and each score's mean.
  - **Picking runs:** `BASE=` and `HEAD=` choose others; each `make eval` now names its run in `evals/out/`.
  - **Gating:** it exits 1 on a regression.
- **Tested:** 6 tests (3 for the fallback, 3 for the comparison). ADK and LangGraph projects pass `make check`.

- **Install in one line, with no clone.**
  - **The command:** `uvx supreme-lead new [flags]`, or `uvx --from git+https://github.com/Techcatchers/Supreme-Lead supreme-lead new` for what's on `main`, runs the generator from a wheel (`pyproject.toml`, `supreme_lead/`) that holds it, the scripts beside it, `base/` and `packs/`, versioned from `TEMPLATE_VERSION`.
  - **The Claude Code plugin:** `/plugin install supreme-lead --marketplace Techcatchers/Supreme-Lead`. Its `/supreme-lead:new` skill asks the setup questions, makes the project and checks it, as `AGENTS.md`'s steps do. It adds about 83 tokens to a session.
  - **PyPI:** `release.yml` publishes to PyPI on a `v<TEMPLATE_VERSION>` tag, through trusted publishing. On PyPI's page, the README's links to files in the repo point at that version's on GitHub.
  - **Checks:** CI builds the wheel from the sdist, as the release does, and checks it makes the same project as the clone, file for file. The selftest checks the plugin's version and the packaging.
  - **Tested:** the quick start, made through `uvx` and the wheel, passes `make check` and `make audit`. `claude plugin validate` passes, and the plugin installs in a throwaway HOME.
- **`--update <project>`: a project brought up to today's template, as a branch to review** (ADR 0001, D11).
  - **How:** it renders the project's answers with today's template onto a `template` branch in the project, starting from the setup commit, and merges that into `chore/template-<version>`. The template's changes come in, the project's stay, and a file both changed is a conflict, never overwritten.
  - **Rules and questions:** lockfiles and vendored skills stay as setup made them. Kept rules take today's wording, and new questions take their defaults. `.template.json` now records the rules switched off.
  - **Where:** `supreme-lead --update`, a line in each project's day-0 guide, and the plugin skill.
  - **Tested:** the selftest checks a template change, addition and removal against a project's own edit. A project from before tracing took its 15 files with a README edit, a new file and a config change kept, then passed `make check`. A clash was a conflict, and a second update found nothing to do.
### Changed
- **The name is final: Supreme Lead** (ADR 0001), with the tagline *"Best practices from the first commit, not the fiftieth. Organization-wide."* `NOTICE`, `AGENTS.md`, this file's title, the first-commit message and the generated `Makefile`, `HANDOFF.md` and `CHANGELOG.md` no longer say `project-template`.
- **Made for forks, so an organization can make it its own.** `TEMPLATE_SOURCE` in `init_project.py` names where projects get the template; each project's day-0 guide uses it for `--update`, and the selftest checks the plugin's skill agrees.
  - **README:** a new "Make it your organization's" section, and a fork nudge in the tip at the top and in Contributing.
  - **CONTRIBUTING.md** starts with a fork.
  - **The examples** use the `supreme-lead` command instead of a clone.
- **Node 26**, the Active LTS since 2026-10-28 (Node 24 is in maintenance): `.nvmrc`, the web `engines` and `@types/node`, and the web dev image move together. The frontend guideline says when to move to the next LTS, and Dependabot no longer proposes Node or `@types/node` majors, which move by hand (Renovate already keeps to LTS majors).
- **`make images` tags the commit only from a clean tree.** With uncommitted changes it tags `latest` alone, so no pushable tag holds code that isn't in the commit it names.
- **The README, for the public release, under the working name Supreme Lead** (ADR 0001): the pitch and the headline numbers first, a diagram of how a project is made, the benchmarks (the 7 Dec agent-session study, charted, and the Day-0 table), a comparison with Superpowers as a complementary tool; "How it compares": what it gives together and nowhere else (dated, from each project's README), a table against the other project generators (Agents CLI, the Full Stack FastAPI Template, the FastAPI LangGraph Agent Template), each linked, and a roadmap of where they're ahead, a feature table and a roadmap. The reference sections are folded, word for word, into collapsible sections, and the clone path is `~/supreme-lead`.
- **The validation log moved from the README to `docs/validation.md`,** unchanged.
- **ADR 0001, D9: the public repo keeps its history, rewritten** in a separate clone with the chosen identity and no internal names, instead of starting from one fresh commit (the user, 19 Dec). The name's open question records the working name.
- **`init_project.py`, `ask.py`, `rules.py`, `design.py` and `selftest.py` are formatted with ruff:** whitespace and line wrapping only. Four renders (the full stack, the quick start, a LangGraph API on Azure CI and GCP, and a site alone) are byte-identical before and after, bar `.template.json`'s timestamp.
- **Subagents when they pay, not a pipeline on every change** (ADR 0004). A generated project's main session builds and tests most changes itself; `code-reviewer` still reviews every change but a docs-only one. `ui-dev` and `backend-dev` take a large or parallel part, and `qa-tester` a big test pass. Their descriptions no longer invite delegation on every change, and `docs/guidelines/claude-code-setup.md` says when a subagent pays.
- **Every pinned dependency at its latest release (19 Dec 2026).**
  - **Python 3.15:** `.python-version`, `requires-python`, ruff's and Pyright's targets, and both API image stages (`uv:0.14.0-python3.15-trixie-slim`, `python:3.15-slim-trixie`).
  - **uv 0.14.0** (`UV_VERSION`, from 0.9.21). Its breaking changes since 0.10 don't touch how the template uses uv.
  - **Libraries:** `litellm` 1.114.2 and `langgraph` 1.3.5.
  - **Gate tools:** ruff 0.17.8 (pyproject, pre-commit and this repo's lint).
  - **Frontend:** Next.js and `eslint-config-next` 16.5.3, and the web's other packages at their latest minors. TypeScript stays on 6.0, because `typescript-eslint` and `eslint-config-next` accept TypeScript below 6.1, and TypeScript 7 is out.
  - **Terraform:** AWS ~> 6.75, AzureRM ~> 5.16 and Google ~> 8.12; Azure CI's Terraform is 1.17.3.
  - **Tested:** an ADK project with Next.js, Docker and Terraform on GCP, and a LangGraph API project, each pass `make setup`, `make check` and `make audit`. The first also passes `make images` and `make scan`.
  - **Removed:** LangGraph's warning filter for `langsmith`, since 0.18 no longer calls the deprecated `asyncio.iscoroutinefunction`.
  - **Not moved:** PostgreSQL stays on 17. It matches the managed databases in the three cloud packs, so it moves with them.
- **A docs-only change runs no CI checks,** in generated projects and in this repo.
  - **Generated GitHub projects:** a new `changes` job reads the PR's merge commit, or a push's range since main's last tip. Every other job waits for it and skips when only docs changed. The commit-subject check still runs with `--changelog no`.
  - **Generated Azure projects:** Azure already skipped docs-only PRs. It now uses the same docs rule, skips the CHANGELOG check too, and on `main` compares with the pipeline's last green run, so a batched run covers every merge since it.
  - **The rule for projects:** docs are `docs/`, Markdown at the root or in `.github/`, `.claude/` or `infra/`, `LICENSE` and `NOTICE`. Markdown anywhere else is code.
  - **Required checks still pass:** jobs skip at job level, which counts as passing. A workflow skipped by a trigger path filter would leave a required check pending and block the merge. Any doubt runs everything: an event with no diff, a commit that can't be fetched, or a builds API that doesn't answer.
  - **This repo:** `.github/actions/changes` gates the selftest, both renders, ruff, the workflow lint and dependency review. CodeQL and gitleaks still run on every PR: the ruleset's code scanning rule needs a CodeQL result, and a doc can leak a secret. Docs here are `docs/`, Markdown at the root or directly in `.github/`, the issue forms, `LICENSE` and `NOTICE`; never `base/` or `packs/`.
  - **The renders are now two jobs,** using `.github/actions/render`, because a skipped matrix job may not report under the check names the ruleset requires.
  - **Selftest:** it checks each rule on 22 project paths and 18 repo paths, and that every generated job but `changes` and `commits` waits for `changes`.
- **Each CI job runs only for its own area,** in generated projects and here, extending the docs-only rule.
  - **Generated projects:** `changes` sorts the changed files into python, web, images and terraform. The CI, the Makefile and `security/` run every job, and so does a new weekly run, so the audits and the image scan see new advisories.
  - **This repo:** each render runs only for the generator, `base/` and the packs it renders (a Docker, IaC or Azure pack change runs the selftest alone). Ruff runs for Python, the workflow lint for `.github/`, and the dependency review for manifests and actions.
  - **Selftest:** it checks 37 project paths and 26 repo paths, and each render's pattern against `init_project.py`'s packs for its flags.
- **The README's Day-0 numbers, rerun for 1.0.0** with `bench/day0.py`'s method: 12 runs, all green. Day 0 now has 33 Python tests at 96% coverage (the tracing facade's OTLP path runs only with an endpoint) and 6 import contracts. Each Claude session loads about 1,710 to 2,210 tokens, up from 1,590 to 2,050 with the guard rule and the subagent guidance. Warm, the quick start reaches green in 31 s, the full stack in 67 s and the LangGraph API in 28 s; cold, in 1.9, 2.9 and 1.8 minutes.
- **Base images pinned by digest** (OpenSSF Scorecard's Pinned-Dependencies): the API image's uv and Python stages, and the web dev image's Node.
  - **How they move:** Dependabot or Renovate moves the Python and Node digests in the weekly PRs. The uv digest moves with `UV_VERSION`, beside it in `init_project.py` as `UV_IMAGE_DIGEST`.
  - **Selftest:** it fails a `FROM` with no digest, and a uv image that isn't `UV_IMAGE_DIGEST`. ADR 0003 records that `--pull` no longer brings in a newer base.
  - **Tested:** a full-stack render passes `make images`, `make scan` and the web image build.
- **`SECURITY.md` links to the private report form,** and says a vulnerability is disclosed in a GitHub security advisory once a fix is released, on a date agreed with the reporter (Scorecard's Security-Policy).
- **The import contracts use import-linter's `ignored_imports`,** since `ignore_imports` is deprecated.

### Fixed
- **Azure CI read every `.md` file as docs,** agent prompts included. A PR that changed only `app/agents/answer/prompt.md` skipped the python job, so its tests and evals never ran. Markdown under `app/` is now code.
- **The commit subject check accepts `style` and git's own `Revert "…"` and `Reapply "…"` subjects,** so a `git revert` no longer fails the `commits` job. `versioning.md` lists `style` and `revert`.
- **The README's note on accepting a vulnerability** pointed to `AUDIT_ACCEPTED` in `make/backend.mk`; since 1.0.0-beta.2 it's `security/audit-accepted.txt`.
- **A generated project's GitHub CI pinned `astral-sh/setup-uv@v10`, a tag that doesn't exist** (setup-uv publishes full versions only), so its `python` and `images` jobs would fail at their first step. They pin `v10.4.2`. The template's own CI had the same pin; it hadn't run on GitHub yet.

### Security
- **Node 26.15.1, for CVE-2026-143945** (critical: memory corruption in `JSON.parse()`, in Node 26.0.0 to 26.15.0). `.nvmrc` and the web dev image pin 26.15.1 and `engines` requires it; the frontend guideline says a Node security release moves all three the same day.
- **`google-adk` 2.17.1** (from 2.16.0), for 2.17.0's security fixes: OAuth state is checked when an `LlmAgent` resumes, and A2A file URIs are denied by default. A fresh ADK render with Next.js passes `make setup`, `make check` (the eval's replay included) and `make audit`.

## [1.0.0-beta.2] - 2026-12-16

What shipping a production project taught: scan the image as well as the lockfiles, keep one list of accepted vulnerabilities, and let a project choose its change log (ADRs 0002 and 0003).

### Added
- **A change log question at setup** (ADR 0002): `--changelog yes|no`, `yes` by default. `yes` keeps `CHANGELOG.md`, now its own `changelog` pack, and the CI check that every PR adds an entry. `no` makes the git history the change log: no `CHANGELOG.md`, the docs, checklists and PR templates ask for Conventional Commits with a `Deploy notes:` footer, release notes come from `git log <last tag>..HEAD`, and a `commits` CI job (both providers) fails a PR with a commit subject that isn't a Conventional Commit. The option labels give each choice's pros and cons, in the prompt and in `--questions`. The selftest renders both and fails a `no` project with any mention of a CHANGELOG; the template's LangGraph CI render uses `no`.
- **An image vulnerability scan** (ADR 0003). With Docker and a backend, `make scan` runs Trivy 0.77.0, pinned by digest, on the image `make images` built: a fixable high or critical vulnerability in its OS or Python packages fails it. The `images` CI job runs it after the build, on both providers; Azure also rebuilds and rescans when `security/` changes.
- **One list of accepted vulnerabilities, `security/audit-accepted.txt`** (ADR 0003), read by `make audit` (pip-audit's `--ignore-vuln`, through `AUDIT_ACCEPTED` in the Makefile) and by `make scan` (Trivy's ignorefile). `audit-web` now pipes `npm audit --json` through `scripts/npm_audit_gate.mjs`, so an npm advisory can be accepted too: npm audit has no per-advisory ignore.
- **Weekly dependency-update PRs:** `.github/dependabot.yml` with GitHub CI (uv, npm, the Dockerfiles, Terraform and the actions, minor and patch grouped), and `renovate.json` with Azure CI, with a day-0 note on running Renovate there. Both leave the uv image alone: it moves with `UV_VERSION`.
- **A `vendor-neutral` working rule:** no customer or third-party product names, real tenant URLs or real people's emails in code, tests, prompts or docs; your own branding is exempt. A pre-commit hook checks staged files against the untracked `.git/info/vendor-denylist`, so the list of names is never committed; with no list it passes. Switched off, the hook goes too, which the selftest checks.

### Changed
- **The API image takes Debian's security fixes and drops pip:** its runtime stage runs `apt-get upgrade` and uninstalls pip (uv installed everything in the build stage), and `make images` builds with `--pull`. The image is labelled `org.opencontainers.image.revision` with the commit and tagged with `git describe` as well as `latest`, so a pushed tag names its commit; `make tidy` removes those tags. The deploy order in the infrastructure guide pushes that tag.
- **pytest collects every `test_*.py` in the repo,** not only `tests/`, so a new test folder can't be left out of `make test`; `norecursedirs` skips the web, infra, docs and tool folders, and `evals/`, which `make eval` runs.
- **The local stack's host ports come from `.env`** (`API_PORT`, `WEB_PORT`, `DB_PORT`), so two projects can run side by side, and `/api/health` names its service (`{"status": "ok", "service": "<slug>"}`), so a check against another project's API on the same port fails.
- **The backend guideline and rule add: fixtures never sit on a runtime path.** No default that reads a test or sample file, so a missing setting fails instead of serving fake data.
- **`AUDIT_ACCEPTED` moved** from `make/backend.mk` to the base Makefile, which reads it from `security/audit-accepted.txt`.

### Fixed
- **`make check` failed on a new project whenever the `security-audit` skill was copied into it** (no global copy, as in CI and on a first install): the skill now ships Python files, and ruff linted them. Ruff skips `.claude/skills/`, as pre-commit already did.

## [1.0.0-beta.1] - 2026-12-07

The first public release: an open-source starter for AI agent projects, built to be set up by coding agents with few tokens (ADR 0001). The agent core, planned as `0.3.0-dev.1`, ships in it.

### Added
- **A five-minute quick start, with no API key** (ADR 0001 D7), first in the README: a FastAPI project with an ADK agent, `make check` green on replayed recordings, then the example agent answering on a local Ollama model, its answer fact-checked: 77 seconds from cold caches, not counting the model's download.
- **`CONTRIBUTING.md`** (every change's checks, adding a pack, what never goes in) and **`SECURITY.md`** (report privately through GitHub's vulnerability reporting; what's in scope). Adding a pack moved there from the README.
- **The template tests itself on GitHub Actions** (ADR 0001 D6). `.github/workflows/ci.yml` runs on every PR and on `main`: `init_project.py --selftest`, then two real projects, an ADK project with Next.js and a LangGraph API project, each through what a new user runs on day 0: `make setup`, `make check` (with the eval's replay) and `make audit`.
- **An example agent, fact-checked against its sources** (ADR 0001 D3). An ADK or LangGraph project gets `app/agents/answer`: it answers a question from the sources it's given, and only from them, and the runtime fact-checks each answer against the same sources (`run(spec, text, facts=)`). Code splits the reply into sentences, as ADK's `hallucinations_v1` does, and a judge on the `fast` alias names the sources that state each one; a reply they state less than 80% of gets one retry, then is a finding, and a failed check is a finding too. A sentence the judge skips, or a source it makes up, counts against the reply. ADK projects run it through ADK's native `GroundingPlugin`, with our judge as its backend, so the citations land on the response and Vertex AI's Check Grounding API is a one-line swap on Google Cloud; LangGraph's `check` node calls the same judge. Its eval, `test_answer.py`, has 10 cases, 3 of them adversarial (two injected sources, one against general knowledge), and replaces the smoke eval; the recordings are from a local `ollama/llama3.1` (ADK 9 of 10, LangGraph 9 of 10, against a 0.8 threshold). An agent that passes no facts makes no judge call.
- **The LangGraph runtime adapter** (ADR 0001 D3). A LangGraph project's `app/agents/runtime` runs the same `Spec` as ADK's with the same `run(spec, text) -> Result`, as a graph: `answer` calls the model facade, `act` runs the tool calls and loops back, `check` reads the reply or sends one retry. A new import contract keeps `langgraph` and `langchain_core` inside the runtime.
- **The ADK runtime adapter** (ADR 0001 D3). An ADK project's `app/agents/runtime` runs a `Spec` (name, model alias, instruction, output model, tools): `run(spec, text)` returns a `Result`, the reply as the output model, or a finding after one retry that says what was wrong. ADK's `LiteLlm` gets the alias's model string and a client that calls the facade, so its calls are logged and evals replay them; the output model is ADK's `output_schema`. A new import contract keeps `google` inside the runtime.
- **Evals replay recorded replies** (ADR 0001 D3). An ADK or LangGraph project's `make eval` plays back `evals/recordings/` through the model facade's own path (LiteLLM's `mock_response`), so it needs no key, costs nothing and gives the same result every run; `make check` and the python CI job run it, on both providers. `make eval LIVE=1` calls the models `.env` names and records each distinct call, with the request it answered, for review and commit; a changed prompt, case or output model fails replay, naming `make eval LIVE=1`, and Claude Code asks before a live run. Each result is a line in `evals/out/<eval>.jsonl` with the alias, prompt hash, dataset version, git SHA and mode.
- **The README says what the template saves,** from three runs per arm on 7 Dec: the same request to fresh sessions with the template and starting from nothing, scored against a checklist written before any ran. At least 1.7 times faster, 1.6 times fewer input tokens and 5.3 times fewer output tokens; no fix rounds against 2 to 4; 36.5 of 37 checklist items against 25 to 27.
- **The model facade, with every model set in `.env`** (ADR 0001 D3 and D4). An ADK or LangGraph project gets `app/facades/llm.py`, the only module that imports LiteLLM (an import contract keeps `litellm` out of `app.api`, `app.domain` and `app.agents`). `complete(alias, messages, output=Model)` calls an alias from `config/models.yaml` and, with `output`, returns the reply as that pydantic model. Each alias's model is `MODEL_<ALIAS>` in `.env` (`MODEL_WORKHORSE=anthropic/claude-opus-5-5`), any model LiteLLM supports, with an optional `MODEL_<ALIAS>_API_BASE` for Ollama, a proxy or Azure. The names have no project prefix, so a model line copies between projects. The API's startup calls `llm.check()`: an unset `MODEL_` variable, or a provider key a chosen model needs (LiteLLM's own names, such as `ANTHROPIC_API_KEY`), stops it, naming the variable. Every call is logged with its alias, model, tokens, cost and latency, never its text. The tests run every call on LiteLLM's `mock_response`, so they need no key. `make setup` writes `.env` from `.env.example` when there's none.
- **The working rules are reviewed at setup** (ADR 0001 D5). Setup shows the defaults (`rules.py`), and the user keeps, switches off, rewords or adds to them; `--rules-off`, `--rule-text` and `--rule` do the same as flags. The chosen rules are the project's `AGENTS.md` "Working rules" list, and the other docs point there or test `rule-<key>`, so a switched-off rule leaves no line, doc mention or permission behind; a reworded one is the user's own, and setup says what the template's enforcement for the old wording was. The selftest checks it on a combination with rules switched off, reworded and added. `.template.json` records the chosen rules.
- **`make tidy`, and its working rule** (`tidy-after-merge`): once a branch merges, it removes the worktrees of branches merged into `main` (a branch just made from `main`, or a worktree with changes, stays) and, with Docker, this project's stopped containers, untagged images and week-old build cache. Named volumes stay; branches stay.
- **A new Claude session can start a project** (ADR 0001 D10). The template's own `AGENTS.md` and `CLAUDE.md` give the steps, and `init_project.py --questions` prints every question, option, default and working rule as JSON, so an agent asks the user and passes flags without reading the scripts.
- **An Apache-2.0 licence** (`LICENSE`, the canonical text, and `NOTICE`), and ADR 0001 (`docs/adr/`), the plan for releasing the template as an open-source starter kit for agent projects. References to the project the template was first used on are gone from the README and this file.
- **A dependency audit, in CI and locally** (`make audit`). The backend's `audit-py` runs pip-audit (pinned, 2.10.1) on `uv.lock`'s production packages, and the frontend's `audit-web` runs `npm audit --omit=dev --audit-level=high`; each is the last step of its stack's CI job, on both providers. Any known vulnerability fails it unless its ID is in `AUDIT_ACCEPTED` (`make/backend.mk`, empty), listed with why and what fixes it. The self-review checks it.

### Changed
- **`google-adk` 2.16.0** (from 2.14.0), for the `GroundingPlugin`; the audit is clean and `google-genai` moves to 3.7. A runner's plugins now go on an ADK `App`, as 2.16 asks.
- **The runtime adapters share `runtime/spec.py`** (the spec, the result, reading a reply, the findings) and one test file, which passes unchanged on ADK and on LangGraph. Both stop a run at `CALLS` (10) model calls with a finding: ADK's default was 500, a runaway bill for a model that keeps calling tools.
- **The model facade has two more doorways for runtime adapters:** `llm.model(alias)`, the model an alias names, and `llm.acompletion(alias, **params)`, LiteLLM's whole response (tool calls included), logged like every call. `complete` goes through it.
- **The nightly evals workflow is gone** (`.github/workflows/evals.yml`). It needed a provider key as a CI secret and, with the facade, `MODEL_` variables CI didn't have. Replay runs in the python job instead, and a live run is local (`make eval LIVE=1`); a team that wants a scheduled live run adds it with its own secrets.
- **The template's `AGENTS.md` says what `--git init` does:** the repo with no commit (two fresh sessions in the setup benchmark had to guess).
- **The setup questions moved to `ask.py`,** and `init_project.py` is under 400 lines again. The working rules no longer repeat across `CLAUDE.md`, `HANDOFF.md`, the git guideline, the self-review, the code reviewer and the PR templates: each points to `AGENTS.md`'s list. What every session loads stays about the same, 7,376 characters against 7,176, with the new `make tidy` rule included.
- **A PR's CI counts as green only when its jobs ran** (`AGENTS.md`): a run whose jobs were all skipped, such as one queued after the branch merged, proves nothing.

### Fixed
- **A new LangGraph project passes `make check`.** LangSmith 0.16, which LangGraph installs, calls `asyncio.iscoroutinefunction`, deprecated in Python 3.14, and its pytest plugin loads before any test, so `filterwarnings = ["error"]` stopped every run. A LangGraph project now ignores that one warning from `langsmith`.
- **A project without a frontend no longer gets `web-design-guidelines`,** a skill only UI work uses; with any frontend, `other` included, the code reviewer preloads it (it tested the Next.js flag alone).
- **A new backend project passes `ruff format --check` whatever its name and env prefix.** `app/settings.py` and `app/api/main.py` put a token inside a call that fit on one line only at some lengths: with a prefix of three characters or fewer, or a name over 35, the formatter wanted the line rewritten and `make check` failed on day 0. Both calls now end with a trailing comma, one argument per line, which the formatter keeps at any length.
- **An agents project no longer starts with 40 known vulnerabilities.** `litellm==1.108.2` locked filelock 3.32.7; `litellm==1.109.5`, the first to allow filelock 4, locks 4.3.3, and a fresh ADK or LangGraph project's audit is clean.

## [0.2.0-dev.1] - 2026-11-30

What a real project learned in its first weeks, written for any project: nothing from that project itself.

### Added
- **CI is a choice:** `github` (GitHub Actions, the default), `azure` (Azure Pipelines) or `none` (`--ci`). The `ci-github` and `ci-azure` packs hold each provider's pipeline and PR template, and each pack writes its CI job once per provider (`fragments/ci-github.yaml`, `ci-azure.yaml`), so only the chosen provider's files are generated. Azure Pipelines skips the code jobs on a docs-only change and builds images only when a Dockerfile, the Makefile or a dependency file changes; PR runs are queued by hand where there's no build-validation policy. Both pin uv (`UV_VERSION`), restore uv's download cache in the python job, and build the API image from that cache (`make images UV_SEED=dir`, the Dockerfile's `uv-seed` context), so an image build downloads nothing while `uv.lock` is unchanged.
- **The UI style is decided at project start:** four questions after the look (`--theme`, `--density`, `--tone`, `--shape`), and `DESIGN.md`'s "Decided at project start" section follows them.
  - **Theme:** `light` (the default), `dark`, or `both`. Dark tokens come from each palette's dark end, with the same contrast guarantees as the light ones, checked by `--selftest` for every palette and accent. `both` sets the theme before the first paint (the user's choice, else the OS), adds `web/ui/theme-toggle.tsx` with its test, and runs the e2e screenshots in each theme.
  - **Density** (`comfortable`, `compact`), **tone** (`quiet`, `expressive`) and **app shape** (`app`, `site`): what each means for layout and components is in `DESIGN.md` and the frontend guideline; a data app gets the row-alignment e2e.
- **UI rules that prevent the common mistakes:** the core layout principles in `DESIGN.md`; a big UI change needs an approved design artifact first, kept outside the repo, with its link before any question; screenshots at 1440, 880 and 390, checked for overlap, overflow, stray wraps and sideways scroll at 390; zero axe violations; a skeleton, an error state and an empty state for every view; no "…" in labels; pickers as floating popovers; relative times, exact on hover. `web/e2e/fixtures/shots.ts` runs a page at the three widths and in each theme with axe.
- **Working rules:**
  - commits, pushes and tags always need the user's approval, with no Claude attribution;
  - `feature/*` and `bugfix/*` branches, worked in git worktrees so the main checkout stays on `main`;
  - PRs merged with merge commits, never squash or rebase; branches are never deleted;
  - a commit is checked with `git log -1`, and `git stash` is used only tagged;
  - a PR is ready when its CI is green, queued by hand where the provider doesn't run it;
  - working material (mocks, screenshots, run outputs) lives in `../<slug>-notes/`, never in git;
  - every subagent names its model (Opus at most, never `inherit` or Fable), and a stalled run is stopped early.
  
  `.claude/settings.json` denies a push to `main`, branch deletes and a bare `git stash`; pre-commit's `no-commit-to-branch` refuses a commit on `main` (the setup commit skips it).
- **Backend and ops:** integration tests use Redis db 9 while a compose worker runs; compose's subnet is pinned and `make up` removes orphans; compose doesn't mount `config/`, so a config change needs a rebuild; a test flaky twice is quarantined with a note; `time-machine` for time and pyright's unnecessary-ignore check.
- **Design questions for Next.js projects:** accent colour (`#rrggbb`), neutral palette, corners and font. They become `tokens.css`, the `DESIGN.md` seed, the layout's `next/font` import and `ATTRIBUTIONS.md`. `design.py` derives the rest:
  - the hover shade and tint;
  - the text colour on the accent;
  - the focus ring;
  - contrast-safe neutral shades (text at least 4.5:1, borders at least 3:1).
- **Git choice:** `commit` (default) makes a first setup commit after `make setup`, with the hooks running on it; `init` runs `git init` only; `none`. Flag: `--git`.

### Changed
- **`AGENTS.md`, `CLAUDE.md`, `docs/SELF_REVIEW.md`, `docs/HANDOFF.md` and the guidelines** carry the rules above. The self-review lists its steps and ends with a fuller handover message.
- **The GitHub workflow and PR template moved from `base/` into `ci-github`.** The evals' nightly workflow comes only with `ci=github`, and the GitHub repo is asked only then.
- **Impeccable's own subagents are set to `model: opus`** after it installs.
- **The design gate keeps artifacts outside the repo:** `docs/design/` is gitignored.
- **The project name is asked first.** Projects are created in `~/<project-name>` after a confirmation, and `make setup` then runs (`--no-setup` skips it).
- **The Next.js site is a static export** (`web/out/`), served by the cloud's CDN:
  - AWS: S3 + CloudFront;
  - GCP: Cloud Storage + Cloud CDN behind an HTTPS load balancer, which needs a `domain`;
  - Azure: Storage + Front Door.

  The CDN routes `/api/*` to the API (same origin), and `make publish-web` uploads the site. The production web image and the web runtime services are gone. Compose runs `next dev`, which proxies `/api/*` locally.
- **The API is public on every cloud,** with the app's auth as the boundary. On GCP, ingress is limited to the load balancer.
- **No project-authored skills.** Their guidance now lives in rules and guidelines, and the `agents-adk` and `agents-langgraph` packs are removed.
  - `security-audit` (Cloudflare) and `web-design-guidelines` (Vercel) are required: your global copy is used, otherwise a copy is added to the project (`skills-lock.json`).
  - Impeccable follows the same rule.
  - The subagents preload these skills.
- **`web/ui/` holds every shared component, and the guidelines, rules and agents now say so.**
- **HeroUI v3 is the component library** (replacing shadcn), installed as a package and wrapped in `web/ui/` with a house style:
  - `Button`, `Chip` and `Card` get squarer corners than HeroUI's pills, hairline borders instead of shadows, and a top highlight on solid buttons;
  - `Skeleton` is re-exported as is;
  - `providers.tsx` wires HeroUI links into the Next.js router.
  - The `DESIGN.md` tokens set HeroUI's base colours in `tokens.css`.
  - UI libraries are imported only from `ui/` (ESLint `FACADES`), and `components.json` is gone.
- **Light theme only:**
  - `data-theme="light"` and `color-scheme: light`;
  - no dark styles, theme provider or toggle.
- **The caps apply to imported code** (ported or copy-pasted). That's why the component library is a package.
- **Skeletons and loading states** get their own guideline section:
  - co-located `X.skeleton.tsx`;
  - one `ui/skeleton` primitive and no hub;
  - the same footprint as the real component;
  - `aria-hidden`, and no shimmer under reduced motion.

- **Every project with a UI** (Next.js or `other`) gets `DESIGN.md`, `docs/design/` and the `designer` subagent, from a new `design-system` pack. A new `ui` flag drives this. The look questions are asked for any UI.
- **The README and the Claude setup guide** list what every project contains and the subagents by project type. They explain why `CLAUDE.md`, `AGENTS.md`, `DESIGN.md` and `PRODUCT.md` sit at the root, and that `.claude/` is committed apart from its personal and generated pieces.

### Removed
- **"Require linear history"** from the branch protection advice: it forbids merge commits.

### Fixed
- The Azure Front Door header rule uses azurerm 5.x `modify_response_header`.
- `--selftest` now checks agent frontmatter, and moved to `selftest.py` (with `design.py`, it keeps `init_project.py` under 400 lines).
- `ATTRIBUTIONS.md` is a list, so a substituted font name can't break Prettier's table alignment.
- `web/vitest.setup.ts` runs Testing Library's cleanup after each test. Without Vitest globals, rendered trees leaked into the next test.

## [0.1.0-dev.1] - 2026-11-08

### Added
- **`init_project.py`:** standard library only. It works interactively or through flags, and has a `--selftest`. Defaults: Next.js, FastAPI, Google ADK, Impeccable, AWS, Terraform and Docker. Each choice can also be `none` or `other`; an `other` choice writes a proposed ADR plus a HANDOFF task.
- **`base/`:**
  - docs: AGENTS.md, CLAUDE.md, CHANGELOG, PRODUCT.md, README, the self-review, HANDOFF, ADRs, and guidelines for versioning, Day 0, logging and the Claude Code setup;
  - the Claude Code setup: architect, qa-tester and code-reviewer subagents, the self-review and testing skills, and shared permissions;
  - tooling: pre-commit with gitleaks, CI with the changelog gate, VS Code, the Makefile aggregator and `.editorconfig`.
- **Packs:**
  - `frontend-nextjs`, `backend-fastapi`;
  - `agents-common` with `agents-adk` or `agents-langgraph`;
  - `design-impeccable`;
  - `docker`;
  - `iac-terraform` with `iac-terraform-aws`, `-gcp` or `-azure`.
