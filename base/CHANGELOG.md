# Changelog

Every notable change to @@PROJECT_NAME@@ goes in this file. The format follows [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/), and versions follow [Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html). The policy is in `docs/guidelines/versioning.md`.

**How versions progress:**

| Stage | Versions | Python spelling (PEP 440) |
|---|---|---|
| dev | `0.MINOR.PATCH-dev.N` | `0.1.0.dev1` |
| beta | `1.0.0-beta.N` | `1.0.0b1` |
| rc | `1.0.0-rc.N` | `1.0.0rc1` |
| release | `1.0.0` | `1.0.0` |

Dev sits on `0.x` because Semantic Versioning orders pre-release labels alphabetically, so `1.0.0-dev` would sort after `1.0.0-beta`.

## [Unreleased]

### Added
- Generated from project-template v@@TEMPLATE_VERSION@@ on @@DATE@@, with these choices: @@CHOICES@@.

<!-- First version: 0.1.0-dev.1, released when the Day-0 checks pass (docs/guidelines/day0.md). -->
