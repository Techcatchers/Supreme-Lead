PRECOMMIT := uv run pre-commit
SETUP += setup-py
LINT += lint-py
FMT += fmt-py
TYPECHECK += typecheck-py
TEST += test-py
AUDIT += audit-py

.PHONY: setup-py lint-py fmt-py typecheck-py test-py test-int audit-py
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

# A known vulnerability you can't fix yet: add its ID here with why, what fixes it and when it goes.
# Any vulnerability not listed fails the audit.
AUDIT_ACCEPTED :=
audit-py:  ## pip-audit on the locked production packages (uv.lock, without the dev group)
	@req=$$(mktemp); uv export --frozen --no-dev --no-hashes --no-emit-project --quiet -o $$req \
	  && uvx --quiet pip-audit==2.10.1 -r $$req --no-deps --disable-pip --progress-spinner off \
	  $(foreach v,$(AUDIT_ACCEPTED),--ignore-vuln $(v)); status=$$?; rm -f $$req; exit $$status
