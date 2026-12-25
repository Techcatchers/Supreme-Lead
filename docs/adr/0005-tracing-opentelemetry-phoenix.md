# 0005: Tracing with OpenTelemetry, and Phoenix in the local stack

**Status:** Accepted (19 Dec 2026, the user chose Phoenix).

## Context
The agent guideline promised "one span per run, model call and tool call", but a generated project had no tracing. Every model call was only a log line, with its alias, model, tokens, cost and time.

The open-source backends people ask for, as of 19 Dec 2026:
- **Langfuse:** MIT outside `ee/` and owned by ClickHouse; 38.8k stars. It adds prompt management and an eval UI. Self-hosted, it's seven services: web, worker, an AI gateway, ClickHouse, MinIO, Redis and PostgreSQL.
- **Arize Phoenix:** one container; 12.7k stars. It's under the Elastic License 2.0, so it's source-available rather than OSI open source: free to run, but not to offer as a hosted service.

Both read OpenTelemetry (OTLP). So do most clouds' tracing (Cloud Trace, X-Ray, Azure Monitor), Grafana and Datadog.

## Decision
- **OpenTelemetry is the standard, behind a facade.** `app/facades/tracing.py` is the only module that imports `opentelemetry`, which an import contract enforces.
  - **What gets a span:** each agent run (`invoke_agent`), model call (`chat`) and tool call (`execute_tool`).
  - **Naming:** spans are named by the GenAI conventions (`gen_ai.*`), and they carry OpenInference's kinds and token counts, which Phoenix reads.
  - **Our own attributes:** the alias, the cost, and the run's outcome (an output or a finding).
- **The backend is configuration.** OpenTelemetry's own variables in `.env` choose it: `OTEL_EXPORTER_OTLP_ENDPOINT`, plus `OTEL_EXPORTER_OTLP_HEADERS` for a key. With no endpoint set, tracing is off, so day 0 still needs nothing.
- **No text by default.** Spans hold names, numbers and timings. Prompt, reply and tool text goes on only with the conventions' own switch, `OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT=true`. ADK would record text by default, so the runtime passes it a `TelemetryConfig` on every run.
  - **Errors too (25 Dec 2026):** a failure's message can quote the prompt, the reply or a tool's input, and both our spans and ADK's recorded it. A filter before the exporter now leaves only the error's type, and a finding goes on the run by its kind (`output_unfit`).
- **The same spans on both frameworks.**
  - **ADK** emits spans of its own; the facade adds its attributes to ADK's model-call span rather than opening a second one, so tokens aren't counted twice.
  - **LangGraph** emits none, so the runtime opens the run's and the tools' spans.
- **Phoenix in `make up`.** Its UI is at http://localhost:6006, and its traces live in a volume.
  - **Auth is off** (it's on by default since Phoenix 23), so the api and the evals need no token.
  - **It's published on 127.0.0.1 only,** so no one else on the network can reach it.
- **The evals trace too** when `.env` names an endpoint. `make eval` replays recorded replies, so Phoenix shows traces with no API key.
- **Langfuse is documented as an endpoint and a key** in `.env.example`, not shipped as a service.

## Options rejected
- **Langfuse in `make up`:** seven services for local development.
- **A vendor SDK in the code (Langfuse's or Phoenix's):** the backend would stop being configuration, and changing it would mean changing code.
- **OpenInference's instrumentors** (`openinference-instrumentation-google-adk`, `-litellm`, `-langchain`):
  - **Python 3.15:** the LiteLLM and LangChain ones don't install on it (`requires-python <3.15`).
  - **Double spans:** they would add a second set of spans beside ADK's.
  - **Our attributes:** they don't know our aliases or findings.
- **Jaeger as the local viewer:** it's Apache-2.0, but it has no view of tokens, cost or LLM calls.

## Consequences
- **One `.env` line moves the traces:** to Langfuse (`…/api/public/otel` with Basic auth), a cloud's collector, or nowhere.
- **Version cap:** OpenTelemetry follows the agent framework's limits. ADK 2.17.1 holds it at 1.45.2, and LangGraph projects get the newest.
- **Licence:** Phoenix's Elastic License matters only to someone hosting Phoenix as a service for others.
- **Tested:** both frameworks give the same span tree, with no text by default. `make up` brings Phoenix up, and the evals' traces arrived under the project's name.
