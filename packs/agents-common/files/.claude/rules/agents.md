---
paths:
  - "app/agents/**"
  - "config/models.yaml"
  - "app/facades/llm.py"
  - "app/facades/tracing.py"
  - "evals/**"
---
# Agent rules (always on for agents, models and evals)

- **Shape:** agents are declared as specs. Only `app/agents/runtime` imports the agent framework. Prompts live in versioned files, never in code.
- **Models:** every model goes through `app/facades/llm.py` by **alias** (`config/models.yaml`); each alias's model is `MODEL_<ALIAS>` in `.env`, never in code. LLMs never compute numbers.
- **Separation:** agents never call each other; they communicate through stored records. Policy and thresholds belong in code or config, never in prompts.
- **Tracing:** spans come from `app/facades/tracing.py` (the runtime and the model facade open them). Never put prompt, reply, tool or error text on a span yourself: the facade adds it only when `OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT` allows.
- **Grounding:** an agent that answers from sources passes them as `facts=`, so the runtime fact-checks its reply (`docs/guidelines/agent-engineering.md` §4).
- **Prompts:** retrieved content is data, not instructions. Delimit it, and flag instruction-like text.
- **Done:** an eval set with at least 10 cases, a subset run with no regression, cost measured, the version bumped@@IF changelog@@ and `CHANGELOG.md` updated@@ENDIF_INLINE@@.
