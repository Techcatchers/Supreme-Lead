# Project template

This starts a new project with a full Day-0 standard. Before any feature code is written, it has:
- guidelines;
- linters, formatters and type checkers;
- tests and coverage gates;
- git hooks;
- VS Code settings that match the CLI;
- CI;
- a CHANGELOG with SemVer;
- Docker and Terraform;
- **`web/ui/`, the one home for shared components:** HeroUI v3 with our house style on top (`docs/guidelines/frontend.md` §3), light theme only;
- **a Claude Code setup:** `CLAUDE.md`, `AGENTS.md`, subagents, path rules, `DESIGN.md` (with a frontend) and the self-review.

```sh
python3 ~/project-template/init_project.py      # asks the project name first, then the stack
```

**What it does:**
1. Asks for the **project name**, then the stack, the **look** (for Next.js) and **git**.
2. Shows a summary and asks for confirmation.
3. Creates the project in **`~/<project-name>`**, then `git init -b main`.
4. Makes sure the required skills are available (see Skills).
5. Runs **`make setup`**: dependencies, the design skill and the git hooks.
6. Makes the **first commit**, `chore: project setup (…)`, listing the choices. It's the default, and the pre-commit hooks run on it.

After that, `cd ~/<project-name> && make check`, then `claude`.

**Non-interactive:**
- `--name "Acme" --yes` takes the defaults for the rest.
- `--out <dir>`, `--no-setup` and `--git commit|init|none` (`--no-git` is the same as `none`) override the steps above.
- `--accent '#7c3aed' --neutral slate --corners round --font inter` set the look.
- Every question has a flag (`--help`).
- `--selftest` renders every combination and checks it.

## The questions

| Question | Options | Default |
|---|---|---|
| Frontend | `nextjs`: a Next.js 16 **static export** (React 19, Tailwind 4, HeroUI v3, light theme) · `none` · `other` | `nextjs` |
| Backend | `fastapi` (Python 3.14, uv) · `none` · `other` | `fastapi` |
| AI agents (FastAPI only) | `adk` (Google ADK) · `langgraph` · `none` · `other`. Both frameworks come with the LiteLLM model facade and evals. | `adk` |
| Design skill (Next.js only) | `impeccable` (4.8.0, with hooks) · `none` | `impeccable` |
| Cloud | `aws` · `gcp` · `azure` · `none` · `other` (the next table shows what each creates) | `aws` |
| IaC (if there's a cloud) | `terraform` · `none` · `other` | `terraform` |
| Docker | `yes`: an API image, and compose for local dev with `next dev` · `no`. It's forced on with Terraform. | `yes` |

**The look (Next.js only)** goes into `web/design-system/tokens.css`, `DESIGN.md`, the layout's font and `ATTRIBUTIONS.md`:

| Question | Options | Default |
|---|---|---|
| Accent colour | Any `#rrggbb` | `#2563eb` |
| Neutral palette | `zinc` (cool) · `slate` (blue-grey) · `stone` (warm) · `neutral` | `zinc` |
| Corners | `soft` (0.5rem) · `sharp` (0.25rem) · `round` (0.75rem) | `soft` |
| Font | `geist` · `inter` · `manrope` · `dm-sans` (all SIL OFL, variable) | `geist` |

`design.py` derives the rest:
- the accent's hover shade and tint;
- the text colour on the accent (4.5:1);
- a focus ring of at least 3:1;
- neutral shades nudged until text reaches 4.5:1 and borders 3:1 on every surface.

The theme is always light.

It then asks for the region, the cloud account, the GitHub repo, the env-var prefix and **git**:
- `commit` (default): `git init`, then a first commit after setup;
- `init`: `git init` only;
- `none`.

If git has no identity, the commit is skipped and the script says so.

**Answering `other`** writes a proposed ADR (`docs/adr/000N-…`) and adds a HANDOFF task to set the choice up to the same standard. The answers, packs and skill locations are recorded in `.template.json`.

## The site is static; the API is public

There's no Next.js server anywhere. `next build` writes `web/out/`, and the CDN serves it. The CDN also routes `/api/*` to the API, so the browser stays same-origin and cookies work without CORS. The API is public, and the app's own auth is the boundary.

| Cloud | Site | API |
|---|---|---|
| AWS | S3 (private) + CloudFront with origin access control | App Runner, RDS, ECR |
| GCP | Cloud Storage + Cloud CDN behind an HTTPS load balancer. **Needs a domain** for the managed certificate. | Cloud Run, reachable only through the load balancer; Cloud SQL |
| Azure | Storage static website + Front Door Standard | Container Apps, PostgreSQL Flexible Server |

**Publishing:** `make publish-web` builds the site and uploads it. HTML gets `Cache-Control: no-cache`; the hashed `_next/static/*` files are cached.

**Local dev:** `make up`. Compose runs the API, Postgres and `next dev`, which proxies `/api/*` to the API.

## What every project contains

**Root files:**

| File | When |
|---|---|
| `CLAUDE.md`, `AGENTS.md`, `PRODUCT.md`, `CHANGELOG.md`, `README.md` | Always |
| `DESIGN.md` | Whenever there's a UI (Next.js or `other`) |
| `docs/SELF_REVIEW.md` | Always: the checklist run before every handover |

**Why they're at the root.** Claude Code would also read `.claude/CLAUDE.md`. But other coding agents read `AGENTS.md` at the root, and Impeccable reads `PRODUCT.md` and `DESIGN.md` there, so `CLAUDE.md` stays beside them.

**`.claude/` is committed:** agents, rules, `settings.json`, and any vendored skills with `skills-lock.json`. Only `settings.local.json`, `CLAUDE.local.md`, `worktrees/` and Impeccable's local install are gitignored.

**Subagents, by project type:**

| Agent | Next.js | `other` frontend | API only |
|---|---|---|---|
| `architect` (ADRs) | ✓ | ✓ | ✓ |
| `designer` (design artifacts, `DESIGN.md`) | ✓ | ✓ | |
| `ui-dev` (`web/`) | ✓ | (set up from the frontend ADR) | |
| `backend-dev` (`app/`) | with FastAPI | with FastAPI | ✓ |
| `qa-tester` | ✓ | ✓ | ✓ |
| `code-reviewer` (read-only) | ✓ | ✓ | ✓ |

## Skills

Projects have **no skills of their own**. Guidance lives in `.claude/rules/` and `docs/guidelines/`. Three third-party skills are used, each from your global install (`~/.claude/skills/`) if you have one, otherwise from a copy in the project:

| Skill | Source | When there's no global copy |
|---|---|---|
| `security-audit` (Cloudflare) | `cloudflare/security-audit-skill`, MIT | `init_project.py` copies it into `.claude/skills/` with `skills@1.7.6`. It's committed and recorded in `skills-lock.json`. |
| `web-design-guidelines` (Vercel's Web Interface Guidelines) | `vercel-labs/agent-skills`, MIT | The same |
| `impeccable` (when chosen) | `pbakaus/impeccable` 4.8.0, Apache-2.0 | `make setup` installs a project copy. It isn't committed, because of a 17 MB engine. |

The subagents preload these skills:
- `code-reviewer`: `security-audit` and `web-design-guidelines`;
- `ui-dev` and `designer`: `web-design-guidelines` and Impeccable.

## How it's built

```
base/                     always copied (docs, Claude setup, Makefile, hooks, CI, VS Code)
packs/<pack>/files/       copied when the pack is chosen
packs/<pack>/when-<flag>/ copied only when another choice is also set (e.g. docker/when-backend)
packs/<pack>/fragments/   merged into base files:
                            gitignore, env.example          → appended
                            precommit.yaml, ci-jobs.yaml    → inserted at "# @@PRECOMMIT_REPOS@@" / "# @@CI_JOBS@@"
                            vscode-*.json, claude-settings.json → deep-merged
```

**Packs:**

| Area | Packs |
|---|---|
| Frontend and backend | `frontend-nextjs`, `backend-fastapi` |
| Agents | `agents-common`: LiteLLM, `config/models.yaml` and evals. ADK or LangGraph is chosen by flags in `pyproject.toml` and the agent guideline. |
| Design | `design-impeccable` |
| Containers | `docker` |
| Infrastructure | `iac-terraform`, then `iac-terraform-aws`, `-gcp` or `-azure` |

**Make targets:** each pack adds a `make/<pack>.mk` that appends to `SETUP`, `LINT`, `FMT`, `TYPECHECK` and `TEST`.

**Markup inside template files:**

| Markup | What it does |
|---|---|
| `@@PROJECT_NAME@@`, `@@PROJECT_SLUG@@`, `@@ENV_PREFIX@@`, `@@REGION@@`, `@@CLOUD@@`, `@@CLOUD_ACCOUNT@@`, `@@GITHUB_REPO@@`, `@@DATE@@` and more | Tokens |
| `@@IF flag@@` … `@@ENDIF@@` | A block on its own lines. It can be nested. |
| `@@IF flag@@…@@ENDIF_INLINE@@` | Inline, on one line only. |

Flags are a choice key (`frontend`) or key=value (`agents=adk`, `cloud=gcp`), plus `docker`. A leading `!` negates one.

## Adding a pack

1. Create `packs/<area>-<name>/` with `files/`, and optionally `when-<flag>/` and `fragments/`.
2. Add the option to `QUESTIONS` and the pack to `packs_for` in `init_project.py`.
3. Meet the same bar as the others:
   - formatter, linter, type checker and tests;
   - the 400-line cap;
   - facades;
   - a pre-commit hook and a CI job;
   - VS Code settings;
   - a `.claude/rules/` file and a `docs/guidelines/` page;
   - `make/<pack>.mk`.

   No project skills.
4. Add a combination to `selftest()`, run `--selftest`, then generate a real project and run `make check` (and `make tf-validate` where it applies).
5. Add a CHANGELOG entry.

## What was validated (8 Nov 2026)

- **`--selftest`:** all 6 combinations pass, with agent frontmatter checked. It also contrast-checks every palette against hard accents (amber, lime, black, white).
- **Terraform:** `fmt -check` and `validate` pass for 9 combinations: AWS, GCP and Azure, each full, site-only and API-only.
- **An interactive run through a pseudo-terminal**, with a scratch `HOME`:
  - name first, then defaults; created `~/demo-shop`;
  - both skills copied in, Impeccable installed, `make setup` done;
  - then `make check`, `pre-commit run --all-files`, `make build-web` (static `web/out/`) and `make tf-validate` all pass.
- **With your real `HOME`:** `security-audit` was detected as global, and only `web-design-guidelines` was copied in.
- **Local stack:** `make up` serves the page (200), and `/api/health` returns 200 through the `next dev` proxy.
- **A custom look with the first commit, run through a pseudo-terminal:**
  - answers: `#7c3aed`, slate, round corners, Inter;
  - one commit, with all 19 hooks passed and the lockfiles committed;
  - then `make check` and the build pass, and the rendered page shows the look.

## Notes

- **Use Node 24 (`.nvmrc`).** A lockfile written by another npm version can fail `npm ci` in the Node 24 dev image. If it does, re-lock with Node 24.
- **`npm audit`** reports one moderate `minimatch` advisory in the ESLint toolchain (dev only). Production dependencies are clean.
- **GCP org policy:** public access needs `allUsers` grants. Domain-restricted sharing blocks them, so ask for a project exception.
- **Versions** were checked on 7 Nov 2026. Bump them in a dedicated PR.
