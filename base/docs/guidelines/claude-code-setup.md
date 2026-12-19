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
@@IF design@@
| `.claude/agents/impeccable-*.md` | Impeccable's own subagents, written by its installer on `make setup` | No |
@@ENDIF@@
| `../@@PROJECT_SLUG@@-notes/` | Working material, outside the repo: design artifacts and their screenshots (`design/`), reports and run outputs | No |

**Why these files sit at the root.** Claude Code also accepts `.claude/CLAUDE.md`. But other tools expect their files at the root:
- other coding agents read `AGENTS.md` there;
- Impeccable reads `PRODUCT.md` and `DESIGN.md` from the project root.

So `CLAUDE.md` stays beside them, and `@AGENTS.md` resolves without a path.

**`.claude/` is committed.** Agents, rules, `settings.json` and the vendored skills are team config. Only the personal and generated pieces are gitignored:
- `settings.local.json` and `CLAUDE.local.md`;
- `worktrees/`;
- Impeccable's local install (when chosen).

## Subagents
| Agent | Model | Use for |
|---|---|---|
| `architect` | opus | ADRs for cross-cutting changes. Edits `docs/` only. |
@@IF ui@@
| `designer` | opus | HTML design artifacts for the design gate; maintaining `DESIGN.md` and `PRODUCT.md` |
@@ENDIF@@
@@IF frontend@@
| `ui-dev` | opus | A large, self-contained part of `web/`, built from approved designs, or the web side of parallel work |
@@ENDIF@@
@@IF backend@@
| `backend-dev` | opus | A large, self-contained part of `app/`, its tests and migrations@@IF agents@@, agents and evals@@ENDIF_INLINE@@, or the API side of parallel work |
@@ENDIF@@
| `qa-tester` | sonnet | Big test passes: end-to-end and accessibility suites, a new layer of tests, triaging a noisy suite. Edits tests only. |
| `code-reviewer` | opus | Read-only, ranked findings on every change before the handover (docs-only changes aside) |

**When a subagent pays.** It starts with an empty context, re-reads `AGENTS.md`, the guidelines and the code, and hands back a summary, so the user's intent thins at each handoff. Anthropic measured multi-agent work at about 15 times the tokens of a chat, and coding has fewer truly parallel tasks than research. So the main session builds and tests most changes itself, and a subagent is for:
- **a review with fresh eyes** (`code-reviewer`): it doesn't share the author's blind spots, and it can't edit;
- **a decision or a design** (`architect`@@IF ui@@, `designer`@@ENDIF_INLINE@@), which comes before the code;
- **work that splits cleanly**@@IF frontend@@: both sides of a feature against an agreed API contract, in parallel@@ENDIF_INLINE@@, or a large, self-contained part;
- **noisy output** you'd rather not keep in the main session: a big test pass, long logs, a wide search.

It doesn't pay for a small change, for one change handed from role to role, or for edits that touch each other.

**Models:**
- **Every agent names its model:** Opus for architecture, design, building and review; Sonnet for routine testing.@@IF rule-subagent-models@@ The working rules in `AGENTS.md` set the limits.@@ENDIF_INLINE@@
@@IF design@@
- Impeccable's installer writes its own agents; check each names `opus` or `sonnet` after `make setup`.
@@ENDIF@@

**Maintaining agents:**
- **Descriptions decide automatic delegation,** so keep them specific. Only the agents worth a cold start on every change they match say "Use proactively": the reviewer, the architect@@IF ui@@ and the designer@@ENDIF_INLINE@@.
- **Agent files are code:** change them through a PR@@IF changelog@@ with a CHANGELOG entry@@ENDIF_INLINE@@.
- **Add a new agent only** when an existing one can't cover a recurring job.
- **Check that every skill an agent preloads exists,** after Day 0 and after every upgrade.

## Skills
The project has **no skills of its own**. Rules say what must hold; guidelines say how and why. `security-audit` is required@@IF ui@@, and so is `web-design-guidelines` with a frontend@@ENDIF_INLINE@@@@IF design@@; Impeccable comes with the design choice@@ENDIF_INLINE@@. Each one is used from your global install (`~/.claude/skills/`) when it's there; otherwise the project has its own copy.

| Skill | Source | Licence | Used by | If it's not global |
|---|---|---|---|---|
| `security-audit` | `cloudflare/security-audit-skill` | MIT | `code-reviewer`; security questions and audits | `init_project.py` copies it into `.claude/skills/` (recorded in `skills-lock.json`) |
@@IF ui@@
| `web-design-guidelines` | `vercel-labs/agent-skills` (Web Interface Guidelines) | MIT | `ui-dev`, `designer`, `code-reviewer` | The same |
@@ENDIF@@
@@IF design@@
| `impeccable` | `pbakaus/impeccable` 4.8.0 | Apache-2.0 | `designer`, `ui-dev`; the design hooks | `make setup` installs it into the project, not committed (it has a 17 MB engine). No live mode or Chrome extension. |
@@ENDIF@@

**Missing one on your machine** (for example after cloning)? Install it globally: `npx skills add cloudflare/security-audit-skill -g -a claude-code`, or the same with `vercel-labs/agent-skills --skill web-design-guidelines`. Re-check licences when you upgrade.

## Permissions
| Rule | Covers |
|---|---|
| **Allow** | Read-only and check commands |
| **Ask** | @@IF rule-approve-commits@@Commits, tags and pushes; @@ENDIF_INLINE@@resets and rebases; dependency changes@@IF iac@@; `terraform apply` and `destroy`@@ENDIF_INLINE@@ |
| **Deny** | `.env` files, `~/.ssh`; force pushes, pushes to `main`@@IF rule-keep-branches@@, deleting a branch (local or remote)@@ENDIF_INLINE@@@@IF rule-tagged-stash@@, a bare `git stash`@@ENDIF_INLINE@@ |

**Don't widen** the allow list to writes or networked commands without a PR that explains why.

## Hooks
| Hook | Runs |
|---|---|
@@IF design@@
| Impeccable's design detector (`.claude/settings.json`) | At session start; after each Edit or Write to a UI file (5 s); at the end of each turn, a deeper pass (30 s) |
@@ENDIF@@
@@IF rule-guard-destructive@@
| The destructive-command guard (`.claude/hooks/guard.py`) | Before every Bash command (5 s at most): asks before force pushes, hard resets, recursive deletes outside the project, `terraform destroy`, dropping a table or a volume, and deleting cloud resources; refuses to delete `/` or `~` or to write to a disk. It needs `python3`. |
@@ENDIF@@
| Git hooks (pre-commit) | Not Claude hooks: they run on commit and push for everyone |

**Before adding a Claude hook:** it must be fast (under 5 s per edit) and deterministic, it must not write to an external system, and it needs a PR.

## Workflow
**The flow:** architect (ADR)@@IF ui@@ → designer (artifact, then **the user approves**)@@ENDIF_INLINE@@ → build and test in the main session (a developer agent for a large or parallel part, `qa-tester` for a big test pass) → `code-reviewer` → `docs/SELF_REVIEW.md` → the handover → **the user approves** → commit on the branch, push it and raise a PR to `main` → CI green → **the user merges**. The git steps are in `versioning.md`.

@@IF ui@@
- **Design questions come after the link.** When an artifact is ready, put its full `file://` link at the top of the message, then the options, then the questions. Never open a question prompt before the user has the link: it hides the conversation.
@@ENDIF@@
- **Working material stays out of git.** Brief every agent that makes mocks, screenshots, reports or run outputs to write them to `../@@PROJECT_SLUG@@-notes/` or `/tmp`. Refer to a design by its name, never by a path in the repo.
- **Stop a stalled run early.** An agent, a test loop or a long job that spins, repeats the same failure, or makes calls with no new signal gets stopped and retried with a tighter scope. For example, stop a research agent that has made more than 5 calls without converging.

## Keeping it healthy
- **One source per fact.** Rules say *what must hold*; guidelines say *how* and *why*. Link instead of copying.
- **Review `.claude/` changes in PRs** like code.
- **`CLAUDE.md` stays under 200 lines.**
- **Memory holds user preferences.** Facts and decisions live in the repo.
