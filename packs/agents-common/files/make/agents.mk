.PHONY: eval
eval:  ## run the eval suite (docs/guidelines/agent-engineering.md)
	@if ls evals/test_*.py >/dev/null 2>&1; then uv run pytest evals; else echo "No evals yet: add evals/test_smoke.py (evals/README.md)"; fi
