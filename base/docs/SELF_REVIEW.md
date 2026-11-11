# Self-review: run this before handing over any change

Go through every section. Each item ends with one of:
- **✓**: done, with evidence;
- **n/a**: doesn't apply;
- **✗**: not done. Say why in the handover.

**How to run it:** run `make check` and `pre-commit run --all-files` and keep their real output; render any changed screens and look at them; fix what you can; end with the §9 message. Don't commit: propose the commit for approval.

**Never claim something was verified unless it actually ran.** Name what was skipped, and report failing checks with their output.

## 0. Scope
- [ ] I re-read the request. Everything asked for is done, and nothing unrequested slipped in: no extra features, refactors or dependencies.
- [ ] Wherever a rule had to bend, I **stopped and asked** instead of working around it.

## 1. My own diff
- [ ] I read `git diff` (and any untracked files) top to bottom.
- [ ] Every change has a reason I can state in one line. Nothing is stray.

## 2. Correctness
- [ ] I traced the real flow end to end: inputs, outputs, error paths, empty states, boundaries.
- [ ] **Bug fixes target the root cause.** I grepped every caller of the function I touched.
- [ ] **No silent fallbacks.** Money is integer minor units, times are timezone-aware UTC, and tools with side effects are idempotent.

## 3. Tests (evidence required)
- [ ] I added or updated tests at the right layer, **ran them**, and the handover lists each command with its result.
@@IF agents@@
- [ ] **For agent, prompt or model changes:** the eval set exists, the subset ran, there's no regression, and cost is measured.
@@ENDIF@@

## 4. Tooling is green
- [ ] `make check` passes, and `pre-commit run --all-files` passes.
- [ ] VS Code shows **0 problems** in the files I touched.

## 5. Architecture
- [ ] **No direct third-party imports** outside their facade. Files are at most 400 lines, and each function is defined above its callers.
@@IF agents@@
- [ ] **Models through LiteLLM aliases only.** LLMs never compute numbers.
@@ENDIF@@
@@IF frontend@@

## 6. UI
- [ ] **Big change?** If so, the design artifact was **approved before coding**, and the handover links to it.
- [ ] **Design system only:** `DESIGN.md` tokens, `rem` units, shared components come from `web/ui/`, and any new shared one was added there.
- [ ] **I looked at it:** I rendered and checked the changed screens. Every view has a skeleton, an error state and an empty state.
- [ ] **Accessibility:** zero axe violations; keyboard paths checked.
- [ ] **New assets** are listed in `web/ATTRIBUTIONS.md`.
@@ENDIF@@
@@IF design@@
- [ ] **Impeccable:** hook findings resolved; `/impeccable audit` and `/impeccable critique` run.
@@ENDIF@@

## 7. Security and logs
- [ ] **No secrets or personal data** in code, logs, fixtures or prompts.
- [ ] **Logs** go through the facade with registered events and correlation IDs; no `print` or `console`.

## 8. Docs, versioning and cleanup
- [ ] **`CHANGELOG.md`** has an entry under Unreleased. Docs or an ADR are updated if behaviour or decisions changed.
- [ ] **Nothing left behind:** no debug code, scratch files or stray containers.
- [ ] **Nothing committed and nothing tagged.** That waits for the user's approval.

## 9. The handover message
```
What changed:     <what and why>
Files:            <list or diff stat>
Verified by:      <commands and results; screenshots for UI>
Not done or risks: <anything ✗, skipped checks, follow-ups>
Needs your call:  <decisions or approvals>
Proposed commit:  <type(scope): summary>, for your approval
CHANGELOG:        <entry under Unreleased · suggested version>
```
