TEST += eval

.PHONY: eval
eval:  ## the evals on recorded replies (no key); LIVE=1 calls the models in .env and records them
	LIVE=$(LIVE) uv run pytest evals
