"""Model facade: the only module that imports LiteLLM.

Code asks for an alias from `config/models.yaml` (`workhorse`, `everyday`, `fast`, or one you add).
Each alias's model comes from the environment, `MODEL_<ALIAS>` in `.env`: any model LiteLLM
supports, as `provider/model`. Changing a model or a provider never touches code. Provider keys use
LiteLLM's own names (`ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, ...), which LiteLLM reads itself.

An alias can name a fallback, `MODEL_<ALIAS>_FALLBACK`, which a call goes to when its model fails
after its retries. It's never silent: each fallback call is a warning in the log and marked on its
span, and an alias with none set has none.

`check()` runs at startup, so an unset `MODEL_` variable or a missing provider key stops the app
there, naming it. Every call is logged with its alias, model, tokens, cost and time; never its text.
Each call is a span too (`app/facades/tracing.py`), with the same numbers.
"""

import os
import time
from functools import cache
from pathlib import Path
from typing import Any, cast, overload

import litellm
import yaml
from dotenv import load_dotenv
from litellm.router import Router
from pydantic import BaseModel

from app.facades import tracing
from app.facades.logging import get_logger

# LiteLLM's own types are partial, so it's reached through Any and every value is typed where it leaves.
_litellm: Any = litellm

ROOT = Path(__file__).resolve().parents[2]
MODELS_YAML = ROOT / "config" / "models.yaml"
DOTENV = ROOT / ".env"
_ENV = "os.environ/"
_log = get_logger("llm")


class ModelConfigError(Exception):
    """`config/models.yaml` or the environment can't serve an alias."""


def _resolve(params: dict[str, Any], missing: list[str]) -> dict[str, Any]:
    """Each `os.environ/NAME` becomes its value. `model` must be set; anything else unset is left out."""
    resolved: dict[str, Any] = {}
    for key, value in params.items():
        if not (isinstance(value, str) and value.startswith(_ENV)):
            resolved[key] = value
        elif found := os.environ.get(name := value.removeprefix(_ENV)):
            resolved[key] = found
        elif key == "model":
            missing.append(name)
    return resolved


def _fallbacks(
    entries: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], dict[str, str]]:
    """The fallback deployments `.env` sets (`MODEL_<ALIAS>_FALLBACK`), and each alias's fallback model.
    A fallback keeps its alias's settings, such as the timeout, but never its address."""
    deployments: list[dict[str, Any]] = []
    models: dict[str, str] = {}
    for entry in entries:
        if not (backup := entry.get("fallback")):
            continue
        shared = {
            key: value
            for key, value in entry["litellm_params"].items()
            if key not in ("model", "api_base")
        }
        params = _resolve({**shared, **backup}, [])
        if "model" in params:
            alias = entry["model_name"]
            deployments.append(
                {"model_name": f"{alias}.fallback", "litellm_params": params}
            )
            models[alias] = params["model"]
    return deployments, models


@cache
def _config() -> tuple[Router, dict[str, str], dict[str, str]]:
    load_dotenv(
        DOTENV, override=False
    )  # .env fills only what the environment doesn't set
    config = cast(
        "dict[str, Any]", yaml.safe_load(MODELS_YAML.read_text(encoding="utf-8"))
    )
    missing: list[str] = []
    model_list: list[dict[str, Any]] = [
        {
            "model_name": entry["model_name"],
            "litellm_params": _resolve(entry["litellm_params"], missing),
        }
        for entry in cast("list[dict[str, Any]]", config["model_list"])
    ]
    if missing:
        names = ", ".join(sorted(set(missing)))
        raise ModelConfigError(
            f"Set {names} in .env: each is a LiteLLM model, such as anthropic/claude-sonnet-5-5."
        )
    models: dict[str, str] = {
        entry["model_name"]: entry["litellm_params"]["model"] for entry in model_list
    }
    backups, fallbacks = _fallbacks(cast("list[dict[str, Any]]", config["model_list"]))
    keys = sorted(
        {
            key
            for entry in [*model_list, *backups]
            for key in cast(
                "list[str]",
                _litellm.validate_environment(
                    model=entry["litellm_params"]["model"],
                    api_base=entry["litellm_params"].get("api_base"),
                )["missing_keys"],
            )
        }
    )
    if keys:
        raise ModelConfigError(
            f"Set {', '.join(keys)} in .env: the models it names need them."
        )
    router = Router(
        model_list=[*model_list, *backups],
        fallbacks=[{alias: [f"{alias}.fallback"]} for alias in fallbacks],
        **config.get("router_settings", {}),
    )
    return router, models, fallbacks


def check() -> None:
    """At startup: bad config raises here. Logs what each alias resolves to, and its fallback."""
    _, models, fallbacks = _config()
    for alias, model in sorted(models.items()):
        _log.info("llm.ready", alias=alias, model=model, fallback=fallbacks.get(alias))


def model(alias: str) -> str:
    """The LiteLLM model an alias names (`MODEL_<ALIAS>`), for a framework that needs the string."""
    models = _config()[1]
    if alias not in models:
        raise ModelConfigError(
            f"No alias {alias!r} in config/models.yaml; it has {', '.join(sorted(models))}."
        )
    return models[alias]


async def acompletion(alias: str, *, own_span: bool = True, **params: Any) -> Any:
    """One raw call by alias: LiteLLM's whole response, for a runtime adapter that reads tool calls.
    Logged and traced as every call is; `complete` is the doorway for everything else.
    `own_span=False`: the framework opened the call's span already (`tracing.model_call`)."""
    name = model(alias)
    started = time.monotonic()
    with tracing.model_call(alias, name, params.get("messages"), own=own_span) as span:
        response: Any = await cast("Any", _config()[0]).acompletion(
            model=alias, **params
        )
        usage = getattr(response, "usage", None)
        tokens_in = cast("int", getattr(usage, "prompt_tokens", 0) or 0)
        tokens_out = cast("int", getattr(usage, "completion_tokens", 0) or 0)
        hidden = cast("dict[str, Any]", getattr(response, "_hidden_params", None) or {})
        cost = hidden.get("response_cost")
        headers = cast("dict[str, Any]", hidden.get("additional_headers") or {})
        fell_back = bool(headers.get("x-litellm-attempted-fallbacks"))
        span.usage(
            model=getattr(response, "model", None),
            tokens_in=tokens_in,
            tokens_out=tokens_out,
            cost_usd=cost,
            fallback=fell_back,
        )
        span.output(response.choices[0].message.model_dump(exclude_none=True))
    if fell_back:
        served = _config()[2].get(alias)
        _log.warning("llm.fallback", alias=alias, model=name, fallback=served)
        name = served or name
    _log.info(
        "llm.call",
        alias=alias,
        model=name,
        fallback=fell_back,
        tokens_in=tokens_in,
        tokens_out=tokens_out,
        cost_usd=cost,
        ms=round((time.monotonic() - started) * 1000),
    )
    return response


@overload
async def complete(
    alias: str, messages: list[dict[str, Any]], *, output: None = None, **kwargs: Any
) -> str: ...
@overload
async def complete[T: BaseModel](
    alias: str, messages: list[dict[str, Any]], *, output: type[T], **kwargs: Any
) -> T: ...
async def complete(
    alias: str,
    messages: list[dict[str, Any]],
    *,
    output: type[BaseModel] | None = None,
    **kwargs: Any,
) -> Any:
    """One call by alias. With `output`, the reply is parsed into that model and a reply that
    doesn't fit raises pydantic's ValidationError. Other keywords go to LiteLLM as they are."""
    response = await acompletion(
        alias, messages=messages, response_format=output, **kwargs
    )
    text = cast("str", response.choices[0].message.content or "")
    return output.model_validate_json(text) if output else text
