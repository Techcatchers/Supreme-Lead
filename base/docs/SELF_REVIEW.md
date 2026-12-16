# Self-review: run this before handing over any change

**Who:** the coding agent and anyone else making a change. Run it after the work is done and **before** reporting back. It's mandatory.

Go through every section. Each item ends with one of:
- **✓**: done, with evidence;
- **n/a**: doesn't apply;
- **✗**: not done. Say why in the handover.

**Steps:**
1. Go through every section in order. Don't skip any.
2. Run the commands it asks for and keep their real output: `make check`, `pre-commit run --all-files` and the focused tests.
@@IF frontend@@
3. For UI changes, render the changed screens and look at them (§6).
@@ENDIF@@
4. Fix what you can. Anything still ✗ goes under "Not done or risks"; never present it as done.
5. End with the §9 message.@@IF rule-approve-commits@@ Don't commit or tag: propose the commit for approval.@@ENDIF_INLINE@@

**Never claim something was verified unless it actually ran.** Name what was skipped, and report failing checks with their output.

## 0. Scope
- [ ] I re-read the request. Everything asked for is done, and nothing unrequested slipped in: no extra features, refactors or dependencies.
- [ ] Wherever a rule had to bend, I **stopped and asked** instead of working around it.

## 1. My own diff
- [ ] I read `git diff` (and any untracked files) top to bottom, file by file.
- [ ] Every change has a reason I can state in one line. Nothing is stray: no debug edits, and no reformatting of files I didn't otherwise touch.

## 2. Correctness
- [ ] I traced the real flow end to end: inputs, outputs, error paths, empty states, boundaries.
- [ ] **Bug fixes target the root cause.** I grepped every caller of the function I touched.
- [ ] **No silent fallbacks.** Misconfiguration fails loudly.
- [ ] **Data rules hold:** money is integer minor units, times are timezone-aware UTC, and tools with side effects are idempotent.

## 3. Tests (evidence required)
- [ ] I added or updated tests at the right layer, with boundary and exception cases.
- [ ] **I ran them,** and the handover lists each command with its result. Failures and skipped tests are reported as they are.
@@IF agents@@
- [ ] **For agent, prompt or model changes:** the eval set exists, the subset ran, there's no regression, and cost is measured.
@@ENDIF@@

## 4. Tooling is green
- [ ] `make check` passes, and `pre-commit run --all-files` passes.
- [ ] `make audit` passes, or each vulnerability it accepts is in `security/audit-accepted.txt` with why, what fixes it and when it goes.
@@IF docker@@
@@IF backend@@
- [ ] With a Dockerfile or dependency change: `make images && make scan` passes.
@@ENDIF@@
@@ENDIF@@
@@IF frontend@@
- [ ] For web changes: `npm run check` and `npm run build` pass.
@@ENDIF@@
- [ ] VS Code shows **0 problems** in the files I touched.

## 5. Architecture
- [ ] **No direct third-party imports** outside their facade.
- [ ] **Size and order:** files are at most 400 lines, functions sit within the complexity caps, and each function is defined above its callers.
@@IF agents@@
- [ ] **Models through LiteLLM aliases only.** LLMs never compute numbers.
@@ENDIF@@
@@IF frontend@@

## 6. UI
- [ ] **Big change?** If so, the design artifact was **approved before coding**, and the handover links to it.
- [ ] **Design system only:** `DESIGN.md` tokens, `rem` units, shared components come from `web/ui/`, and any new shared one was added there.
- [ ] **I looked at it:** screenshots of every changed state at 1440, 880 and 390 wide, each checked for overlap, overflow, stray wraps and sideways scrolling. Every view has a skeleton, an error state and an empty state.
- [ ] **Layout principles,** each checked:
  - aligned to a shared grid; rows in a repeated list share their columns, and an e2e measures their edges;
  - one primary action per view, with the next step at the top;
  - quiet by default: mark only the exception, with at most one emphasis per row;
  - no layout shift between tabs or states;
  - pickers and menus float as popovers, and never push the page down;
  - plain, specific copy: no "…" in labels, and relative times with the exact time on hover.
- [ ] **Accessibility:** zero axe violations; keyboard paths and focus checked; colour is never the only signal; controls reach 3:1 contrast.
- [ ] **New assets** are copyright-free and listed in `web/ATTRIBUTIONS.md`.
@@ENDIF@@
@@IF design@@
- [ ] **Impeccable:** every hook finding is resolved, or ignored with a reason; `/impeccable audit` and `/impeccable critique` ran on the changed screens.
@@ENDIF@@

## 7. Security and logs
- [ ] **No secrets or personal data** in code, logs, fixtures, prompts or screenshots. Fixtures are synthetic@@IF rule-vendor-neutral@@, with no customer or third-party names (`example.com` hosts)@@ENDIF_INLINE@@.
@@IF backend@@
- [ ] **Access is checked before display,** and SQL is parameterised.
- [ ] **Schema changes** come with a reversible migration and an integration test.
@@ENDIF@@
- [ ] **Logs** go through the facade with registered events and correlation IDs; no `print` or `console`.

## 8. Docs, versioning and cleanup
@@IF changelog@@
- [ ] **`CHANGELOG.md`** has an entry under Unreleased.
@@ENDIF@@
@@IF !changelog@@
- [ ] **Commit messages** are Conventional Commits that say why, with a `Deploy notes:` footer if a deployer must act: they are the change log.
@@ENDIF@@
- [ ] **Docs stay true:** `README.md`, `docs/HANDOFF.md`, the guidelines or an ADR are updated if behaviour, decisions or next steps changed. Comments explain *why*, not *what*.
- [ ] **Nothing left behind:** no debug code, scratch files, stray containers or background processes. No dead code, and no TODO without a linked ticket.
- [ ] **No working material in git:** `git status` shows no mocks, screenshots, reports or run outputs. They live outside the repo.
- [ ] **The working rules in `AGENTS.md`** hold for this change@@IF rule-approve-commits@@: nothing committed or tagged without the user's approval@@ENDIF_INLINE@@.

## 9. The handover message
```
What changed:     <what and why, in one or two lines>
Files:            <list or diff stat>
Verified by:      <commands and results; for UI, the screenshot paths outside the repo>
Not done or risks: <anything ✗, skipped checks, known issues, follow-ups>
Needs your call:  <decisions or approvals: design artifact, scope, rule exceptions>
Proposed commit:  <type(scope): summary>@@IF rule-approve-commits@@, for your approval; nothing committed@@ENDIF_INLINE@@
@@IF changelog@@
CHANGELOG:        <entry under Unreleased · suggested version>
@@ENDIF@@
```
