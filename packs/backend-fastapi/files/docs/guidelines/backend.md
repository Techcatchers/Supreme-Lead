# Backend guidelines (Python, FastAPI)

These rules always apply. CI and the git hooks enforce them, and the editor matches the CLI exactly.

## 1. Stack
The exact versions are locked in `uv.lock`.

| Area | Choice |
|---|---|
| Runtime | **Python 3.14** with **uv** |
| API | **FastAPI**, **Pydantic v2**, **pydantic-settings** |
| Lint and format | **ruff 0.17** (lint, format, import sort) |
| Types | **pyright 1.1.414**: strict on `app/`. VS Code's Pylance uses the same engine and config. `ty` is beta: optional in the editor, never a gate. |
| Architecture | **import-linter** contracts |
| Tests | **pytest 9** with the **anyio** plugin, pytest-cov (80% gate), hypothesis, asgi-lifespan, httpx |

## 2. Structure and caps
```
app/
  api/        # FastAPI only: app factory, routers, dependencies, error handlers
  domain/     # business logic; stdlib + pydantic + app.facades only
  facades/    # one module per wrapped library or service (logging, http, db, cache…)
  settings.py # validated at boot
tests/
```

| Rule | Limit |
|---|---|
| Module length | **400 code lines** (`scripts/check_py_module_length.py`). Ported or generated modules get no exemption: split them before committing. |
| Complexity | ≤ 10 |
| Branches | ≤ 12 |
| Statements | ≤ 50 |
| Arguments | ≤ 6 |
| Returns | ≤ 6 |

**Define before call:** each function sits above its callers.

## 3. Facades (zero direct dependencies)
**Domain code imports only** the standard library, pydantic and `app.facades`. Each wrapped library has exactly one facade:

| Facade | Wraps |
|---|---|
| `app.facades.logging` | structlog |
| `app.facades.http` | httpx and tenacity: timeouts, retries, `Retry-After` |
| `app.facades.db` | SQLAlchemy and Alembic |

**Enforced** by the import-linter contracts in `pyproject.toml`. FastAPI is allowed only in `app.api`.

**Carried rules:**
- no silent fallbacks;
- battle-tested libraries over hand-written retries and caches;
- no unrequested features.

## 4. FastAPI practices
- **App setup:** `create_app()` plus a `lifespan` context manager; startup and shutdown events are deprecated. Use an `APIRouter` per domain.
- **Dependencies:** `Annotated` aliases (`SettingsDep`, `DbSession`, `CurrentUser`). Chain them for validation, such as a `valid_<entity>` dependency that handles 404 and 403 in one place.
- **Async or sync:** `async def` only when awaiting async libraries. Use `def` or `asyncio.to_thread` for blocking SDKs. Ruff's `ASYNC` rules are on.
- **Pydantic:**
  - one shared base schema (`extra="forbid"`, UTC datetimes);
  - API models separate from database models;
  - an explicit `response_model`.
- **Settings:** `pydantic-settings`, with `get_settings()` wrapped in `@lru_cache` and provided as a dependency, overridden in tests.
- **Errors:** RFC 9457 problem+json, including `request_id`. Never leak a stack trace.
- **Long work:** never in a request. Enqueue it, return 202, and accept an `Idempotency-Key` header.
- **The API contract:** OpenAPI with stable `operation_id`s. CI regenerates the frontend's TypeScript types and fails on drift.

## 5. Data
- **Every schema change** goes through a reversible Alembic migration, with an integration test.
- **Repositories return pydantic models,** never ORM objects.
- **Money** is integer minor units. **Times** are `timestamptz` in UTC.

## 6. Testing
| Layer | How | Marker |
|---|---|---|
| Unit | Pure; no network, database or model | *(default)* |
| Property | hypothesis for invariants | *(default)* |
| Integration | Real Postgres (`make up`); a transaction per test, rolled back | `integration` |
| API | `AsyncClient(ASGITransport(app))` inside `LifespanManager`, with `dependency_overrides` | *(default)* or `integration` |
| Live | Real external accounts | `live` (opt-in only) |

**Rules:** no sleeping (use time control), synthetic fixtures only.

**Debugging:**
- the VS Code debugpy configs;
- `pytest -x --lf --pdb`;
- see `docs/guidelines/logging-and-debugging.md`.
