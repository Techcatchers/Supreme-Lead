PRECOMMIT := uv run pre-commit
SETUP += setup-py
LINT += lint-py
FMT += fmt-py
TYPECHECK += typecheck-py
TEST += test-py

.PHONY: setup-py lint-py fmt-py typecheck-py test-py test-int
setup-py:
	uv sync
lint-py:
	uv run ruff check .
	uv run ruff format --check .
	uv run lint-imports
	uv run python scripts/check_py_module_length.py
fmt-py:
	uv run ruff format .
	uv run ruff check --fix .
typecheck-py:
	uv run pyright
test-py:
	uv run pytest --cov --cov-report=term-missing
test-int:  ## needs Postgres (make up)
	uv run pytest -m integration
