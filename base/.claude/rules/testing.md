---
paths:
  - "**/tests/**"
  - "**/*.test.ts"
  - "**/*.test.tsx"
  - "**/e2e/**"
---
# Testing rules (always on in test files)

- **Fixtures:** synthetic only. No live calls in unit tests.
- **Timing:** no fixed sleeps. Use time control, or web-first assertions.
- **Boundaries:** always include boundary and exception cases next to the happy path.
- **Reporting:** report the real command output. A test that's flaky twice is quarantined with a note, never retried until it passes.
