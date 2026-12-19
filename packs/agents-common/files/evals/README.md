# Evals

**No agent change merges without its eval set** (`docs/guidelines/agent-engineering.md`).

- **Run them:** `make eval` plays back the recorded replies in `recordings/`, so it needs no key, costs nothing and gives the same result every time. `make check` and CI run it.
- **Record:** `make eval LIVE=1` calls the models `.env` names and records each distinct call's reply in `recordings/<key>.json`, with the request it answered. Commit the recordings with the change that made them, after reading them. A changed prompt, dataset case or output model is a new call: replay fails, naming `make eval LIVE=1`. A recording nothing calls any more stays until you delete it; `rm -r evals/recordings` before a live run keeps only the ones in use.
- **What replay proves:** the code around the model (parsing, output models, scorers, thresholds) still works on the replies the models gave. Whether a new model or prompt is better is a live run's question: compare its results with the last ones.
- **Compare two runs:** `make eval-compare` puts each eval's last two runs side by side, as Markdown for the PR: pass rates, the cases that regressed or were fixed, and each score's mean. `BASE=<run> HEAD=<run>` picks other runs (a run is named by when it started, the `run` field in `out/`). It exits 1 on a regression. For a model or prompt change: `make eval LIVE=1` before and after, then `make eval-compare`.
- **Datasets:** `datasets/<eval>.jsonl`, versioned. Ground truth comes before metrics.
- **Each eval** is `test_<eval>.py`: it calls the model facade by alias, scores in code against a threshold, and writes each case through the `results` fixture (`conftest.py`) to `out/<eval>.jsonl` (gitignored), with the alias, prompt hash, dataset version, git SHA and mode (`replay` or `live`).
@@IF agents=adk@@
- **ADK agents:** ADK's `AgentEvaluator.evaluate()` with eval sets (`.evalset.json`), custom metrics for the domain scores, and user simulation (`ConversationScenario`) for multi-turn cases.
@@ENDIF@@
@@IF agents=langgraph@@
- **LangGraph agents:** plain pytest over the compiled graph: invoke it with each dataset case, score the results with code (or a calibrated LLM judge through the `fast` alias), and assert against thresholds.
@@ENDIF@@
- **Baselines:** every metric is compared against a simple baseline, such as a single-prompt answer.

**Day 0:** `test_answer.py` evaluates the example agent (`app/agents/answer`) on ten cases, three of them adversarial. Replace both with your first agent and its eval.
