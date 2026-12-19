import pytest
from pydantic import BaseModel, ValidationError
from structlog.testing import capture_logs

from app.facades import llm


class Verdict(BaseModel):
    ok: bool
    reason: str


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


@pytest.mark.anyio
async def test_a_call_by_alias_returns_the_text_and_logs_no_text() -> None:
    with capture_logs() as logs:
        text = await llm.complete(
            "fast",
            [{"role": "user", "content": "secret prompt"}],
            mock_response="hello",
        )
    assert text == "hello"
    call = next(log for log in logs if log["event"] == "llm.call")
    assert call["alias"] == "fast"
    assert call["model"] == "anthropic/claude-test"
    assert "secret prompt" not in str(logs)


@pytest.mark.anyio
async def test_output_parses_the_reply_into_the_model() -> None:
    reply = '{"ok": true, "reason": "fits"}'
    verdict = await llm.complete(
        "everyday",
        [{"role": "user", "content": "x"}],
        output=Verdict,
        mock_response=reply,
    )
    assert verdict == Verdict(ok=True, reason="fits")


@pytest.mark.anyio
async def test_a_reply_that_does_not_fit_raises() -> None:
    with pytest.raises(ValidationError):
        await llm.complete(
            "fast",
            [{"role": "user", "content": "x"}],
            output=Verdict,
            mock_response="not json",
        )


@pytest.mark.anyio
async def test_an_unknown_alias_names_the_ones_there_are() -> None:
    with pytest.raises(llm.ModelConfigError, match="everyday, fast, workhorse"):
        await llm.complete(
            "smartest", [{"role": "user", "content": "x"}], mock_response="x"
        )


def test_an_unset_model_stops_startup_naming_the_variable(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("MODEL_EVERYDAY")
    with pytest.raises(llm.ModelConfigError, match="MODEL_EVERYDAY"):
        llm.check()


def test_a_missing_provider_key_stops_startup_naming_it(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("MODEL_FAST", "openai/gpt-test")
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    with pytest.raises(llm.ModelConfigError, match="OPENAI_API_KEY"):
        llm.check()


def test_an_address_is_used_only_when_set(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MODEL_FAST", "ollama/llama-test")
    monkeypatch.setenv("MODEL_FAST_API_BASE", "http://localhost:11434")
    missing: list[str] = []
    fast = {
        "model": "os.environ/MODEL_FAST",
        "api_base": "os.environ/MODEL_FAST_API_BASE",
        "timeout": 60,
    }
    everyday = {
        "model": "os.environ/MODEL_EVERYDAY",
        "api_base": "os.environ/MODEL_EVERYDAY_API_BASE",
    }
    assert llm._resolve(fast, missing) == {
        "model": "ollama/llama-test",
        "api_base": "http://localhost:11434",
        "timeout": 60,
    }
    assert llm._resolve(everyday, missing) == {"model": "anthropic/claude-test"}
    assert missing == []


def test_with_no_fallback_set_an_alias_has_none() -> None:
    assert llm._config()[2] == {}


@pytest.mark.anyio
async def test_a_fallback_answers_when_the_model_fails_and_says_so(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("MODEL_FAST_FALLBACK", "openai/gpt-test")
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    llm._config.cache_clear()
    with capture_logs() as logs:
        text = await llm.complete(
            "fast",
            [{"role": "user", "content": "x"}],
            mock_response="from the fallback",
            mock_testing_fallbacks=True,  # LiteLLM fails the alias's model on purpose
        )
    assert text == "from the fallback"
    warning = next(log for log in logs if log["event"] == "llm.fallback")
    assert warning["log_level"] == "warning"
    assert warning["fallback"] == "openai/gpt-test"
    call = next(log for log in logs if log["event"] == "llm.call")
    assert (call["model"], call["fallback"]) == ("openai/gpt-test", True)


def test_a_fallback_needs_its_own_key(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MODEL_FAST_FALLBACK", "openai/gpt-test")
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    llm._config.cache_clear()
    with pytest.raises(llm.ModelConfigError, match="OPENAI_API_KEY"):
        llm.check()
