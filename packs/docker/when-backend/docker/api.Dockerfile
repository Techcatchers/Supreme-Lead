# syntax=docker/dockerfile:1
# API image: uv builds the virtualenv, and a slim non-root runtime runs uvicorn.

# uv-seed: uv's download cache from outside the build, when one is given (`make images UV_SEED=<dir>`),
# so the build downloads nothing that cache holds. Empty otherwise.@@IF ci@@ CI passes the cache its python job restores.@@ENDIF_INLINE@@
# To revert: drop this stage, the bind mount and the `cp` below.
FROM scratch AS uv-seed

# uv pinned@@IF ci@@ to CI's version@@ENDIF_INLINE@@, so a seeded cache is in the format this uv reads.
FROM ghcr.io/astral-sh/uv:@@UV_VERSION@@-python3.14-trixie-slim AS build
WORKDIR /app
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=0
# What is still downloaded waits longer and retries more than uv's defaults (30 s, 3 tries).
ENV UV_HTTP_TIMEOUT=120 UV_HTTP_RETRIES=8
COPY pyproject.toml uv.lock ./
RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,from=uv-seed,target=/uv-seed \
    cp -a /uv-seed/. /root/.cache/uv/ && uv sync --frozen --no-dev --no-install-project
COPY app ./app
@@IF agents@@
# Read at runtime. Compose mounts nothing, so a change to it needs a rebuild (`make up`).
COPY config ./config
@@ENDIF@@
RUN --mount=type=cache,target=/root/.cache/uv uv sync --frozen --no-dev

FROM python:3.14-slim-trixie AS runtime
# The base image lags Debian's security fixes, so take them now (`make images` pulls the newest base).
# pip only installs, and uv did that in the build stage: it goes, and its vulnerabilities with it.
RUN apt-get update && apt-get upgrade -y && rm -rf /var/lib/apt/lists/* \
    && python -m pip uninstall -y --root-user-action=ignore pip \
    && useradd --create-home --uid 10001 app
WORKDIR /app
COPY --from=build --chown=app:app /app /app
ENV PATH="/app/.venv/bin:$PATH" PYTHONUNBUFFERED=1
USER app
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=3s CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/health')"
CMD ["uvicorn", "app.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
