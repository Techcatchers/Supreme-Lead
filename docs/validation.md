# What was validated

Every release is checked by hand on fresh renders, beyond what CI runs. Newest first; the README's [Benchmarks](../README.md#benchmarks) have the timed numbers.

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
