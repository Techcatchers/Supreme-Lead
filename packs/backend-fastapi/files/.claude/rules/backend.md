---
paths:
  - "app/**"
  - "tests/**"
  - "scripts/**"
---
# Backend rules (always on in app/, tests/ and scripts/)

- **Facades:** `app/domain` imports only the standard library, pydantic and `app.facades`. FastAPI is used only in `app/api`. `uv run lint-imports` must pass.
- **Data:** money in integer minor units; timezone-aware UTC times; idempotent tools with side effects; no silent fallbacks (settings validated at boot); no default that reads a fixture or sample file at runtime; uploads go to object storage on a presigned URL, and a file the server must parse first is deleted in `finally`.
- **Migrations:** every schema change ships with a reversible Alembic migration and an integration test.
- **Long work:** never in a request. Enqueue it and return 202.
- **Files:** at most 400 code lines, functions within the ruff caps, and each function defined above its callers.
- **Logging:** `app.facades.logging.get_logger` only, never `print`. No secrets or personal data.
- **Integration tests:** while a compose worker runs, use your own Redis database (`REDIS_URL=redis://localhost:6379/9`), or the worker takes the tests' jobs.
@@IF docker@@
- **The api image** holds the code@@IF agents@@ and `config/`@@ENDIF_INLINE@@, and compose mounts nothing into it: after a change, run `make up`, which rebuilds it.
@@ENDIF@@
@@IF changelog@@
- **CHANGELOG:** every change adds its entry under Unreleased (`docs/guidelines/versioning.md`).
@@ENDIF@@
