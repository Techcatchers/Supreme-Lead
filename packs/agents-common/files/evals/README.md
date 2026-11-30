# Evals

**No agent change merges without its eval set** (`docs/guidelines/agent-engineering.md`).

- **Datasets:** `evals/datasets/<eval>.jsonl` (versioned). Ground truth comes before metrics.
- **Harness:** `evals/test_<eval>.py`, run by `make eval`@@IF ci=github@@ and nightly by `.github/workflows/evals.yml`@@ENDIF_INLINE@@.
@@IF agents=adk@@
  - It uses ADK's `AgentEvaluator.evaluate()` with eval sets (`.evalset.json`), custom metrics for the domain scores, and user simulation (`ConversationScenario`) for multi-turn cases.
@@ENDIF@@
@@IF agents=langgraph@@
  - It's plain pytest over the compiled graph: invoke it with each dataset case, score the results with code (or a calibrated LLM judge through the `fast` alias), and assert against thresholds.
@@ENDIF@@
- **Every result** records the model alias, the prompt hash, the dataset version and the git SHA, and is written to `evals/out/` as JSONL.
- **Baselines:** every metric is compared against a simple baseline, such as a single-prompt answer.

**Day 0:** add `evals/test_smoke.py`, a single trivial case, so the pipeline runs end to end.
