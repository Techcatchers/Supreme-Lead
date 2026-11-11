---
paths:
  - "app/**"
  - "tests/**"
  - "scripts/**"
---
# Backend rules (always on in app/, tests/ and scripts/)

- **Facades:** `app/domain` imports only the standard library, pydantic and `app.facades`. FastAPI is used only in `app/api`. `uv run lint-imports` must pass.
- **Data:** money in integer minor units; timezone-aware UTC times; idempotent tools with side effects; no silent fallbacks (settings validated at boot).
- **Files:** at most 400 code lines, functions within the ruff caps, and each function defined above its callers.
- **Logging:** `app.facades.logging.get_logger` only, never `print`. No secrets or personal data.
