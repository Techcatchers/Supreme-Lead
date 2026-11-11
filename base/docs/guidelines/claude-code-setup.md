# Claude Code setup and workflow

The facts here were checked against code.claude.com on 7 Nov 2026.

## Files
| Path | Purpose | Committed? |
|---|---|---|
| `CLAUDE.md` | Lean instructions (under 200 lines). Imports `AGENTS.md` and `docs/HANDOFF.md`. Claude Code reads `AGENTS.md` natively only when there's no `CLAUDE.md`. | Yes |
| `AGENTS.md` | The rules every coding agent reads (Claude Code through the import; Codex, Cursor, Gemini and Copilot directly) | Yes |
| `DESIGN.md` · `PRODUCT.md` | The design system and the product brief. The `designer` and Impeccable read them. `DESIGN.md` exists whenever the project has a UI. | Yes |
| `docs/SELF_REVIEW.md` | The checklist run before every handover | Yes |
| `.claude/settings.json` | Shared permissions (deny → ask → allow, first match wins) and hooks. Identical hooks across settings files run once. | Yes |
| `.claude/settings.local.json` · `CLAUDE.local.md` | Personal overrides | No |
| `.claude/agents/` | Team subagents (below) | Yes |
| `.claude/rules/` | Must-follow rules that load only when matching paths are touched | Yes |
| `.claude/skills/` · `skills-lock.json` | Only third-party skills that aren't installed globally (below). No project-authored skills: guidance lives in rules and guidelines. | Yes (Impeccable: no) |

**Why these files sit at the root.** Claude Code also accepts `.claude/CLAUDE.md`. But other tools expect their files at the root:
- other coding agents read `AGENTS.md` there;
- Impeccable reads `PRODUCT.md` and `DESIGN.md` from the project root.

So `CLAUDE.md` stays beside them, and `@AGENTS.md` resolves without a path.

**`.claude/` is committed.** Agents, rules, `settings.json` and the vendored skills are team config. Only the personal and generated pieces are gitignored:
- `settings.local.json` and `CLAUDE.local.md`;
- `worktrees/`;
- Impeccable's local install (when chosen).

## Subagents
| Agent | Use for |
|---|---|
| `architect` | ADRs for cross-cutting changes. Edits `docs/` only. |
@@IF ui@@
| `designer` | HTML design artifacts for the design gate; maintaining `DESIGN.md` and `PRODUCT.md` |
@@ENDIF@@
@@IF frontend@@
| `ui-dev` | `web/`, built from approved designs |
@@ENDIF@@
@@IF backend@@
| `backend-dev` | `app/`, tests and migrations@@IF agents@@, agents and evals@@ENDIF_INLINE@@ |
@@ENDIF@@
| `qa-tester` | Tests and defect reports. Edits tests only. |
| `code-reviewer` | Read-only, ranked findings before every handover |

**Maintaining agents:**
- Descriptions decide automatic delegation, so keep them specific.
- Agent files are code: change them through a PR with a CHANGELOG entry.

## Skills
The project has **no skills of its own**. Rules say what must hold; guidelines say how and why. Two third-party skills are required, and Impeccable comes with the design choice. Each one is used from your global install (`~/.claude/skills/`) when it's there; otherwise the project has its own copy.

| Skill | Source | Licence | Used by | If it's not global |
|---|---|---|---|---|
| `security-audit` | `cloudflare/security-audit-skill` | MIT | `code-reviewer`; security questions and audits | `init_project.py` copies it into `.claude/skills/` (recorded in `skills-lock.json`) |
| `web-design-guidelines` | `vercel-labs/agent-skills` (Web Interface Guidelines) | MIT | `ui-dev`, `designer`, `code-reviewer` | The same |
@@IF design@@
| `impeccable` | `pbakaus/impeccable` 4.8.0 | Apache-2.0 | `designer`, `ui-dev`; the design hooks | `make setup` installs it into the project, not committed (it has a 17 MB engine). No live mode or Chrome extension. |
@@ENDIF@@

**Missing one on your machine** (for example after cloning)? Install it globally: `npx skills add cloudflare/security-audit-skill -g -a claude-code`, or the same with `vercel-labs/agent-skills --skill web-design-guidelines`. Re-check licences when you upgrade.

## Permissions
| Rule | Covers |
|---|---|
| **Allow** | Read-only and check commands |
| **Ask** | Commits, tags and pushes; resets and rebases; dependency changes@@IF iac@@; `terraform apply` and `destroy`@@ENDIF_INLINE@@ |
| **Deny** | `.env` files, `~/.ssh`, force pushes |

**Don't widen** the allow list without a PR that explains why.

## Keeping it healthy
- **One source per fact.** Rules say *what must hold*; guidelines say *how* and *why*. Link instead of copying.
- **`CLAUDE.md` stays under 200 lines.**
- **Memory holds user preferences.** Facts and decisions live in the repo.
