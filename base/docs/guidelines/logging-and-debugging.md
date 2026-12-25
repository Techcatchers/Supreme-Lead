# Logging and debugging

## Principles
- **One structured schema everywhere:** JSON lines on stdout. Each signal has one job:

  | Signal | Answers |
  |---|---|
  | Logs | What happened |
  | Traces | The flow and the timing |
  | Metrics | How much and how often |

  Don't use logs as metrics.
- **Every line can be correlated:** `request_id` and `trace` are bound automatically, plus the domain IDs.
- **No secrets and no personal data. Ever.** Prompts and raw model output are artifacts, not log lines.
- **Logs go through the facade:** @@IF backend@@`app.facades.logging.get_logger`@@ENDIF_INLINE@@@@IF frontend@@ `web/lib/log.ts`@@ENDIF_INLINE@@. `print` and `console` are blocked by lint.
@@IF agents@@
- **Traces go through theirs:** `app/facades/tracing.py` sends OpenTelemetry spans for agent runs, model calls and tool calls to the OTLP backend that `OTEL_EXPORTER_OTLP_ENDPOINT` names@@IF docker@@ (Phoenix, in `make up`)@@ENDIF_INLINE@@, with no prompt, reply or error text (`docs/guidelines/agent-engineering.md` §3).
@@ENDIF@@

## Record schema

| Field | Example | Notes |
|---|---|---|
| `ts` | `2026-11-24T09:41:07.312Z` | RFC 3339, UTC |
| `severity` | `INFO` | DEBUG, INFO, WARNING, ERROR or CRITICAL |
| `service` · `env` · `version` | `api` · `dev` · `3f2a91c` | The version is the git SHA |
| `logger` | `app.domain.orders` | The module |
| `event` | `order.created` | A **registered** name (see Events) |
| `message` | "Order created" | For people |
| `request_id` · `trace` · `span_id` | `req_7c1…` | Correlation. `request_id` comes from `X-Request-ID`, generated if missing. |
| `user` | `user_12` | A pseudonymous ID, never an email |
| `http` | `{method, route, status}` | The route template, never the raw path |
| `duration_ms` · `outcome` | `842` · `ok` | `outcome` is ok, error, retry, skipped or denied |
| `error` | `{kind, message, stack}` | `stack` at ERROR only |
| `attrs` | `{"retry_after_s": 10}` | Small and allowlisted |

## Events
- **One registry** of event names (`domain.action`), a `StrEnum`. A unit test fails if code logs an unregistered event.
- **Each event says what it carries and what it never carries.** Prefer IDs and counts to text: never a request body, a free-text field or a name.

## Levels
| Level | Use for |
|---|---|
| DEBUG | Local only. Deployed, only for one module at a time, and only while you debug it. |
| INFO | State changes and completed operations. One line per meaningful event, no chatter inside loops. |
| WARNING | Degraded but handled: a retry, a rate limit, a token close to expiry |
| ERROR | Someone or something must act. Includes `error.kind` and the stack. |
| CRITICAL | Data integrity or security at risk; pages the team |

## Redaction
- **Attrs are allowlisted.** Unknown keys are dropped and counted, never logged.
- **A filter masks token and key patterns** (JWTs, `Bearer …`, long base64) in every string field.
- **Never logged:** credentials, and the bodies of auth and callback routes. A server access log that prints raw query strings counts: log the route template instead.

## Correlation
- The web sends `X-Request-ID` and W3C `traceparent` with every API call.
- The API passes both into each queued job's arguments, so a job's lines join its request.
- The domain IDs are bound at the start of any operation scoped to them.

## Debugging playbook
1. **Start from the ID** of the failing thing (request, order, run). Query the logs by that ID.
2. **Follow the trace** to see each call, with its timing.
3. **Reproduce it locally** using the VS Code debug configs. For tests, run `-x --lf --pdb` (pytest), or use the Playwright trace viewer and `vitest --ui`.@@IF backend@@ For a slow query, `EXPLAIN (ANALYZE, BUFFERS)`; queries over 500 ms log `db.slow_query`.@@ENDIF_INLINE@@
4. **Fix the root cause, then add a test** that would have caught it.
5. **Clean up:** no debug code (the hooks block `print` and `console`), no scratch data or throwaway schemas, no stray containers. Never commit `.env`, or a recorded fixture that holds real data.
@@IF docker@@

## Local stack
| Symptom | Usual cause | Fix |
|---|---|---|
@@IF backend@@
| An api code or config change doesn't show | The container still runs the image it was built from: compose mounts no source or config into it | `make up` (it rebuilds); `docker compose restart` doesn't |
@@ENDIF@@
| `make up` fails: "Pool overlaps with other one on this address space" | A pinned subnet is held by a second compose project from this file | `docker network ls`, then stop the other project. Run one stack per machine from this file. |
| A network can't be removed: it has active endpoints | Orphan containers, from services since removed from compose | `docker compose down --remove-orphans` (volumes are kept) |
| After a network change, services can't reach each other by name | Containers still attached to the old network | `docker compose up -d --force-recreate` |
@@IF backend@@
| Integration tests lose queued jobs, or stall | A compose worker takes them from the same Redis database | Run them on their own: `REDIS_URL=redis://localhost:6379/9 make test-int` |
@@ENDIF@@
@@ENDIF@@
