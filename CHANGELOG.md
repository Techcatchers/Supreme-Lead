# Changelog: project template

Every notable change to the template goes here. The format follows [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/); versions follow [Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html): `0.x.y-dev.N` → `1.0.0-beta.N` → `1.0.0-rc.N` → `1.0.0`. `TEMPLATE_VERSION` in `init_project.py` matches the latest entry and is written into each project's `.template.json`.

## [Unreleased]

### Changed
- **The project name is asked first.** Projects are created in `~/<project-name>` after a confirmation, and `make setup` then runs (`--no-setup` skips it).
- **The Next.js site is a static export** (`web/out/`), served by the cloud's CDN:
  - AWS: S3 + CloudFront;
  - GCP: Cloud Storage + Cloud CDN behind an HTTPS load balancer, which needs a `domain`;
  - Azure: Storage + Front Door.

  The CDN routes `/api/*` to the API (same origin), and `make publish-web` uploads the site. The production web image and the web runtime services are gone. Compose runs `next dev`, which proxies `/api/*` locally.
- **The API is public on every cloud,** with the app's auth as the boundary. On GCP, ingress is limited to the load balancer.
- **No project-authored skills.** Their guidance now lives in rules and guidelines, and the `agents-adk` and `agents-langgraph` packs are removed.
  - `security-audit` (Cloudflare) and `web-design-guidelines` (Vercel) are required: your global copy is used, otherwise a copy is added to the project (`skills-lock.json`).
  - Impeccable follows the same rule.
  - The subagents preload these skills.
- **`web/ui/` holds every shared component, and the guidelines, rules and agents now say so.** It's the design system's facade:
  - Radix, cva, `cn`, lucide, react-hook-form and recharts are imported only there (ESLint `FACADES`);
  - `components.json` points `shadcn add` at `ui/`;
  - knip treats `ui/` as public API, and compound components may export their parts from one file.
- **Skeletons and loading states** get their own guideline section, adapted from a production project:
  - co-located `X.skeleton.tsx`;
  - one `ui/skeleton` primitive and no hub;
  - the same footprint as the real component;
  - `aria-hidden` and `motion-safe`.
- **The caps apply to imported code:** code ported from another repo and files written by `shadcn add`. The frontend guideline records which shadcn components pass as-is. `sonner` and `next-themes` join the `ui/**` facades, and shadcn hooks go to `ui/hooks`.

### Fixed
- The Azure Front Door header rule uses azurerm 5.x `modify_response_header`.
- `--selftest` now checks agent frontmatter.
- `web/vitest.setup.ts` runs Testing Library's cleanup after each test. Without Vitest globals, rendered trees leaked into the next test.

## [0.1.0-dev.1] - 2026-11-08

### Added
- **`init_project.py`:** standard library only. It works interactively or through flags, and has a `--selftest`. Defaults: Next.js, FastAPI, Google ADK, Impeccable, AWS, Terraform and Docker. Each choice can also be `none` or `other`; an `other` choice writes a proposed ADR plus a HANDOFF task.
- **`base/`:**
  - docs: AGENTS.md, CLAUDE.md, CHANGELOG, PRODUCT.md, README, the self-review, HANDOFF, ADRs, and guidelines for versioning, Day 0, logging and the Claude Code setup;
  - the Claude Code setup: architect, qa-tester and code-reviewer subagents, the self-review and testing skills, and shared permissions;
  - tooling: pre-commit with gitleaks, CI with the changelog gate, VS Code, the Makefile aggregator and `.editorconfig`.
- **Packs:**
  - `frontend-nextjs`, `backend-fastapi`;
  - `agents-common` with `agents-adk` or `agents-langgraph`;
  - `design-impeccable`;
  - `docker`;
  - `iac-terraform` with `iac-terraform-aws`, `-gcp` or `-azure`.
