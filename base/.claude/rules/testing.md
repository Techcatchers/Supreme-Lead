---
paths:
  - "**/tests/**"
  - "**/*.test.ts"
  - "**/*.test.tsx"
  - "**/e2e/**"
---
# Testing rules (always on in test files)

- **Fixtures:** synthetic only. No live calls in unit tests. Tests that hit real accounts are opt-in@@IF backend@@ (`-m live`)@@ENDIF_INLINE@@ and never in the default run.
- **Timing:** no fixed sleeps. Use time control@@IF backend@@ (time-machine)@@ENDIF_INLINE@@, or web-first assertions.
- **Boundaries:** always include boundary and exception cases next to the happy path.
- **Reporting:** report the real command output.
- **Flaky tests:** a test that's flaky twice is quarantined, never retried until it passes. Skip it with a reason that says what failed and when it passes (alone, not under load), and note it in `docs/HANDOFF.md`.
