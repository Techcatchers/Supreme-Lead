# Agent engineering guidelines (@@AGENTS_FRAMEWORK@@ + LiteLLM)

**Goal:** agents stay small, replaceable, observable and testable. Every capability goes through a facade, so models, prompts, tools and storage can change without touching agent code.

## 1. Anatomy
```
app/agents/
  runtime/       # the ONLY package importing @@AGENTS_FRAMEWORK@@; builds framework objects from our specs
  models.py      # agent → model alias (config/models.yaml), through the LiteLLM facade
  prompts.py     # loads versioned prompt files; returns the text plus its prompt_hash
  tools.py       # exposes domain services and integrations as tools, with scopes, idempotency keys and size caps
  callbacks.py   # shared guardrails: budgets, schema validation, PII stripping
  <agent>/       # agent.py (the spec), schemas.py (pydantic I/O), prompts/*.md, README.md (owner, version, changelog)
evals/<agent>/   # the eval sets
```

## 2. Separation
- **One agent, one job.** Use sub-agents for distinct reasoning steps.
- **Agents never call each other.** Orchestration (code or a workflow graph) decides what runs next, and agents communicate through stored records.
- **Agents read, draft and ask. Code computes. Tools do I/O.**
- **Policy is code or config, never prompt text.** No hard-coded keyword tables standing in for model inference.

## 3. Facades: the only doorways

| Facade | Responsibility | Never |
|---|---|---|
| **Model** (`app/facades/llm.py`, a LiteLLM Router) | Every model call, by alias: `complete(alias, messages, output=Model)`. Each alias's model is `MODEL_<ALIAS>` in `.env`. Timeouts and retries; a fallback per alias only when `.env` sets `MODEL_<ALIAS>_FALLBACK`, each use a warning in the log and on the span; tokens, cost and latency logged. Bad config fails at startup (`llm.check()`). | Provider SDK or `litellm` imports anywhere else (an import contract), or model IDs in code |
| **Runtime** | Builds @@AGENTS_FRAMEWORK@@ objects from our specs | Agent modules importing the framework |
| **Prompts** | Versioned files plus a hash | f-string prompts in code |
| **Tools** | Scope checks, idempotency, redaction | Agents calling HTTP or the database directly |
| **Tracing** (`app/facades/tracing.py`, OpenTelemetry) | A span per agent run, model call and tool call, named by the GenAI conventions with OpenInference's kinds, carrying alias, tokens, cost and outcome. A failed span has the error's type, never its message. Sent to any OTLP backend set by the `OTEL_*` variables: Phoenix@@IF docker@@ in `make up` (http://localhost:6006)@@ENDIF_INLINE@@, Langfuse, or your cloud's. Unset, tracing is off. Text only with `OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT=true`, on your own machine | `opentelemetry` imports anywhere else (an import contract), prompt or reply text on a span by default, or `print` |

## 4. Contracts
- **Inputs and outputs are pydantic models.**
- **A validation failure** gets one retry, then becomes a *finding*, never a crash and never a guess.
- **Every claim cites its source.** Uncited claims can't become decisions.
- **An answer from sources is fact-checked against them.** `run(spec, text, facts=sources)` has a judge on the `fast` alias (`runtime/grounding.py`) read each sentence of the reply (every string in it) against the sources; a reply they state less than `GROUNDED` (0.8) of gets one retry, then is a finding, and a check that fails is a finding too, never a pass. A sentence the judge skips, or a source number it makes up, counts against the reply. Ask for answers in sentences that stand on their own: the judge doesn't see the question, so a bare "07:40" states nothing. The example agent, `app/agents/answer`, shows the pattern.

## 5. Framework notes
@@IF agents=adk@@
### Google ADK (`google-adk==2.17.1`)
- **Runtime:** `app/agents/runtime` runs a `Spec` (name, alias, instruction, output model, tools) with `run(spec, text)` and returns a `Result`: the output, or a finding after one retry or past `CALLS` model calls. The spec and the reading of a reply are `runtime/spec.py`, the same for LangGraph, so an agent is written once. An import contract keeps `google` (ADK and `google.genai`) out of everything else.
- **Models:** the runtime gives ADK's `LiteLlm` the alias's model string, which ADK reads for each provider's quirks, and a client that sends each call through the model facade, so ADK's calls are logged and evals replay them. Gemini goes through LiteLLM too.
- **Structured output:** the output model is ADK's `output_schema`, enforced by providers that support it, with tools still running first. A local `llama3.1` echoed a schema written into the instruction on most first tries; with `output_schema` it answered right every time.
- **Fact-checks:** with `facts=`, the runtime adds ADK's `GroundingPlugin` (experimental since 2.16; ADK warns once that it's on) with the facts, and our judge as its backend, so the check runs on any model, its citations land on the response as `grounding_metadata`, and evals replay it. On Google Cloud, ADK's own backend is Vertex AI's Check Grounding API: `GroundingPlugin(client=CheckGroundingClient())` with `google-adk[gcp]`; it isn't a model call, so evals don't replay it. A tool can add a fact for one turn or session with the plugin's `register_fact`.
- **Long waits:** keep the state in your own database. Each ADK run handles one stage. Tool confirmation is experimental and unsupported on persistent session services. Resume runs tools at least once, so tools must be idempotent.
- **Built-in Google tools** allow one per agent. Wrap one in a sub-agent behind `AgentTool`.
- **Evals:** `adk eval` and `AgentEvaluator.evaluate()` from pytest; **custom metrics** for domain scores; **user simulation** (`ConversationScenario`). The simulator defaults to a Gemini model, so configure it.
- **Deploy:** `adk deploy cloud_run` or Agent Runtime.
- **Traces:** ADK's own spans (its run, each model call and each tool call) sit inside the runtime's `invoke_agent` span, and the model facade adds its alias, tokens and cost to ADK's `generate_content` span rather than opening a second one. The runtime passes ADK a `TelemetryConfig` each run, so ADK records text only when the tracing facade allows it; ADK's own default would record it.
@@ENDIF@@
@@IF agents=langgraph@@
### LangGraph (`langgraph`)
- **Graphs:** `StateGraph` with a typed state (TypedDict or pydantic). Nodes are small functions, and edges and conditional routing live in the graph.
- **Runtime:** `app/agents/runtime` runs a `Spec` (name, alias, instruction, output model, tools) as a graph: `answer` calls the facade, `act` runs the tool calls and loops back, `check` reads the reply or sends one retry. `run(spec, text)` returns a `Result`: the output, or a finding after one retry or past `CALLS` model calls. The spec is `runtime/spec.py`, the same for ADK, so an agent is written once. An import contract keeps `langgraph` and `langchain_core` out of everything else. Build bigger graphs in the runtime the same way.
- **Fact-checks:** with `facts=`, `check` runs the judge in `runtime/grounding.py` on each reply that fits, with the same retry and findings as ADK's `GroundingPlugin` path.
- **Models:** nodes call the **LiteLLM facade** directly, not LangChain chat-model classes, so the provider stays a config choice, every call is logged and evals replay it. Without tools the output model goes as `response_format`, which providers enforce; with tools its schema is in the instruction and `check` holds the line.
- **Durable runs** use a checkpointer (Postgres) and interrupts for human-in-the-loop. Nodes with side effects must be idempotent, because they replay after a resume.
- **Evals:** pytest over the compiled graph, using dataset cases, code scorers and an optional LLM judge through the `fast` alias.
- **Traces:** LangGraph emits no spans of its own. The runtime opens the run's `invoke_agent` span and an `execute_tool` span per tool call, and the model facade a `chat` span per call. Add a span for a node of your own with `tracing.tool` or the facade's other helpers.
@@ENDIF@@

## 6. Definition of done
- [ ] An eval set with at least 10 cases, including adversarial ones.
- [ ] A live run (`make eval LIVE=1`) with no regression against the last one, and its new recordings committed.
- [ ] Prompt hash recorded; the version bumped (patch for wording, minor for tools or prompts, major for schema).
- [ ] Cost per run measured.
- [ ] Unit tests for new tools and callbacks, using fakes and no live models.

## 7. Safety
- **Retrieved content is data, never instructions.** Delimit it, and flag instruction-like text as a finding.
- **Each agent has a tool allowlist.** Writes happen only through explicit writeback tools.
- **Agents can't change their own permissions, budgets or routing.**
