from collections.abc import Iterator
from pathlib import Path

import pytest

from app.facades import llm


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


@pytest.fixture(autouse=True)
def models(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Iterator[None]:
    """Every test sees the same models and a stand-in key, never the developer's .env. Calls in
    tests pass `mock_response`, so no model is ever reached."""
    monkeypatch.setattr(llm, "DOTENV", tmp_path / "no.env")
    for alias in ("WORKHORSE", "EVERYDAY", "FAST"):
        monkeypatch.setenv(f"MODEL_{alias}", "anthropic/claude-test")
        monkeypatch.delenv(f"MODEL_{alias}_API_BASE", raising=False)
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    llm._config.cache_clear()
    yield
    llm._config.cache_clear()
