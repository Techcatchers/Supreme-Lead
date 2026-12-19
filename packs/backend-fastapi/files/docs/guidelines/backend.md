# Backend guidelines (Python, FastAPI)

These rules always apply. The git hooks@@IF ci@@ and CI@@ENDIF_INLINE@@ enforce them, and the editor matches the CLI exactly.

## 1. Stack
The exact versions are locked in `uv.lock`.

| Area | Choice |
|---|---|
| Runtime | **Python 3.15** with **uv**. Move to a newer Python only once FastAPI and the gate tools support it. |
| API | **FastAPI**, **Pydantic v2**, **pydantic-settings** |
| Lint and format | **ruff 0.17** (lint, format, import sort) |
| Types | **pyright 1.1.414**: strict on `app/`. VS Code's Pylance uses the same engine and config. `ty` is beta: optional in the editor, never a gate. |
| Architecture | **import-linter** contracts |
| Tests | **pytest 9** with the **anyio** plugin, pytest-cov (80% gate), hypothesis, asgi-lifespan, httpx, time-machine |

## 2. Structure and caps
```
app/
  api/        # FastAPI only: app factory, routers, dependencies, error handlers
  domain/     # business logic, one package per domain; stdlib + pydantic + app.facades only
  facades/    # one module per wrapped library or service (logging, http, db, cache…)
  settings.py # validated at boot
tests/
```

**Organise by domain** (`app/domain/orders/`), not by technical layer. A domain package has `service.py` for its logic and `schemas.py` for its pydantic models. Plain CRUD needs no service.

| Rule | Limit |
|---|---|
| Module length | **400 code lines** (`scripts/check_py_module_length.py`). Ported or generated modules get no exemption: split them before committing. |
| Complexity | ≤ 10 |
| Branches | ≤ 12 |
| Statements | ≤ 50 |
| Arguments | ≤ 6. Group the rest into a pydantic model or a dataclass. |
| Returns | ≤ 6 |

**Define before call:** each function sits above its callers.

## 3. Facades (zero direct dependencies)
**Domain code imports only** the standard library, pydantic and `app.facades`. Each wrapped library has exactly one facade:

| Facade | Wraps | Never |
|---|---|---|
| `app.facades.logging` | structlog | `print`, `logging.getLogger` |
| `app.facades.http` | httpx and tenacity: timeouts, retries with jitter, `Retry-After` | A bare `httpx` or `requests`; a hand-written retry loop |
| `app.facades.db` | SQLAlchemy and Alembic | Raw SQL in services; ORM objects outside repositories |

**Enforced** by the import-linter contracts in `pyproject.toml`. FastAPI is allowed only in `app.api`. A new library gets its facade and a contract, with the reason in the PR.

**Carried rules:**
- no silent fallbacks;
- fixtures and sample data never sit on a runtime path: no default that reads a file under `tests/` or a sample set, so a missing setting fails instead of serving fake data (the image copies only `app/`@@IF agents@@ and `config/`@@ENDIF_INLINE@@);
- uploads go from the client straight to object storage on a presigned URL, so the API never holds the file. When the server must parse a file before saving it, the copy it writes to disk is deleted in `finally` (or lives in a `tempfile.TemporaryDirectory()`) once it's done, and a test checks it's gone after a good and a bad request: one leaked file per request fills a container's disk;
- battle-tested libraries over hand-written retries, queues and caches;
- no unrequested features.

## 4. FastAPI practices
- **App setup:** `create_app()` plus a `lifespan` context manager that starts and stops pools and clients; startup and shutdown events are deprecated. Use an `APIRouter` per domain, with its `prefix` and `tags`.
- **Dependencies:** `Annotated` aliases (`SettingsDep`, `DbSession`, `CurrentUser`). Chain them for validation, such as a `valid_<entity>` dependency that handles 404 and 403 in one place. They're cached per request.
- **Async or sync:** `async def` only when awaiting async libraries. Use `def` or `asyncio.to_thread` for blocking SDKs. Never block the event loop; ruff's `ASYNC` rules are on.
- **Pydantic:**
  - one shared base schema (`extra="forbid"`, UTC datetimes);
  - API models separate from database models;
  - an explicit `response_model`.
- **Settings:** `pydantic-settings`, with `get_settings()` wrapped in `@lru_cache` and provided as a dependency, overridden in tests. Split them by domain when they grow.
- **Errors:** RFC 9457 problem+json, with `type`, `title`, `status`, `detail`, `instance` and `request_id`. Never leak a stack trace: log the error with its `error.kind`.
- **Long work:** never in a request. Enqueue it, return 202, and accept an `Idempotency-Key` header. `BackgroundTasks` and `asyncio.create_task` are not for real work.
- **The API contract:** OpenAPI with stable `operation_id`s. Generate the frontend's TypeScript types from it, and fail CI on drift.
- **Security:** same-origin CORS, body-size limits, and parameterised SQL only (ruff `S608`).

## 5. Data
- **Sessions:** one per request, through the `DbSession` dependency. A worker opens its own per job.
- **Every schema change** goes through a reversible, reviewed Alembic migration, with an integration test. A shared `MetaData(naming_convention=…)` keeps constraint names stable.
- **Repositories return pydantic models,** never ORM objects. Load relations with `selectinload`, so there are no N+1 queries.
- **Heavy queries** live in a repository, with an integration test and an `EXPLAIN` check. Queries over 500 ms log `db.slow_query`.
- **Money** is integer minor units. **Times** are `timestamptz` in UTC.

## 6. Testing
| Layer | How | Marker |
|---|---|---|
| Unit | Pure; no network, database or model. The whole suite runs in under 30 s, so the pre-push hook stays cheap. | *(default)* |
| Property | hypothesis for invariants | *(default)* |
| Integration | Real Postgres (`make up`); migrations once per session, a transaction per test, rolled back | `integration` |
| API | `AsyncClient(ASGITransport(app))` inside `LifespanManager` (the client alone doesn't run the lifespan), with `dependency_overrides` | *(default)* or `integration` |
| Live | Real external accounts | `live` (opt-in only) |

**Rules:**
- **No sleeping.** Use time-machine for timeouts and expiry.
- **Synthetic fixtures only.**
- **Async tests** use `@pytest.mark.anyio`.
- **A queue shared with the dev stack:** while a compose worker runs, integration tests use their own Redis database (`REDIS_URL=redis://localhost:6379/9`). On the worker's, it takes their jobs and the suite stalls.
- **Flaky twice** means quarantined with a note (`.claude/rules/testing.md`), never retried until it passes.

**Debugging:**
- the VS Code debugpy configs;
- `pytest -x --lf --pdb`;
- `EXPLAIN (ANALYZE, BUFFERS)` for a slow query;
- see `docs/guidelines/logging-and-debugging.md`.

## 7. Python style
- **Types:** pyright strict on `app/`. No `Any` without a comment that says why.
- **Closed sets** are a `StrEnum`.
- **Enforced by ruff:** `pathlib` (`PTH`), timezone-aware datetimes (`DTZ`), no `print` (`T20`), no bare or blind `except` (`E722`, `BLE`), `raise … from` (`B904`), pytest style (`PT`), and bandit's security rules (`S`; `S101` is allowed in tests).
- **Docstrings** (Google style) on public facade APIs. Comments explain *why*, not *what*.

## 8. PR checklist
- [ ] `make check` passes: ruff, pyright, the import contracts, the module length and the unit tests with the coverage gate.
- [ ] A new library has its facade and an import contract.
- [ ] A schema change has its migration and an integration test.
- [ ] New log events are registered. No secrets or personal data are logged.
@@IF changelog@@
- [ ] `CHANGELOG.md` has an entry under **Unreleased** (`docs/guidelines/versioning.md`).
@@ENDIF@@
@@IF docker@@

## 9. Local stack (docker compose)
- **`make up` builds and starts it.** Compose mounts no source or config into the api, so after a change run `make up` again; `docker compose restart` keeps the old image.
- **One stack per machine** from this file. A second compose project from it (`docker compose -p other up`) clashes on ports, and on the subnet if one is pinned.
- **Pin a subnet** only when something must name it, such as an address allowlist. Orphan containers then block the network's recreation: `make up` removes them, and after a network change `docker compose up -d --force-recreate` reattaches the rest.
- **Symptoms and fixes:** `docs/guidelines/logging-and-debugging.md` (Local stack).
@@ENDIF@@
