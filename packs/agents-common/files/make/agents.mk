TEST += eval

.PHONY: eval
eval:  ## the evals on recorded replies (no key); LIVE=1 calls the models in .env and records them
	LIVE=$(LIVE) uv run pytest evals

.PHONY: eval-compare
eval-compare:  ## the last two eval runs side by side (BASE= and HEAD= pick others); fails on a regression
	uv run python -m evals.compare $(if $(BASE),--base $(BASE)) $(if $(HEAD),--head $(HEAD))
