---
paths:
  - "web/**"
---
# Frontend rules (always on in web/)

- **Big UI changes** need an **approved design artifact** first (`docs/guidelines/frontend.md` §2). It lives outside the repo, in `../@@PROJECT_SLUG@@-notes/design/`. Give its `file://` link before asking any design question.
- **Shared components live in `web/ui/` and nowhere else** (`docs/guidelines/frontend.md` §3). Reuse one before building. A component that a second feature needs moves there. UI libraries (HeroUI, React Aria, lucide, react-hook-form, recharts) are imported only inside `ui/`. Every component there is HeroUI's, plus our house style.
@@IF !theme=dark@@
@@IF !theme=both@@
- **Light theme only** (`data-theme="light"`). No dark styles, theme provider or toggle unless the project lead asks.
@@ENDIF@@
@@ENDIF@@
@@IF theme=dark@@
- **Dark theme only** (`data-theme="dark"`). No light styles, theme provider or toggle unless the project lead asks.
@@ENDIF@@
@@IF theme=both@@
- **Light and dark themes.** The OS picks the theme on a first visit, and the user's toggle overrides it. Components use tokens only and never branch on the theme. Test, screenshot and check contrast in both.
@@ENDIF@@
- **Styling:** `DESIGN.md` tokens only (`web/design-system/tokens.css`), `rem` units.
- **Layout:** `DESIGN.md`'s core layout principles hold on every screen: a shared grid for repeated rows, one primary action, quiet by default, no layout shift, clamped text, and one component per pattern.
- **Copy and controls:** no "…" in labels (buttons, menu items, links, titles). Pickers and menus float as anchored popovers and never push the page down. Times are relative, with the exact time on hover; never a raw ISO timestamp. SHAs stay as they are.
- **Libraries:** wrapped libraries are imported only from their facade paths (`web/eslint.config.mjs` `FACADES`).
- **Files:** at most 400 lines and one exported component per file. **That includes ported and copy-pasted code.** Split it before committing; never add a blanket disable.
- **States:** every view has a skeleton, an error state and an empty state. The skeleton is `X.skeleton.tsx` next to `X.tsx`: built from `ui/skeleton`, `aria-hidden`, the same footprint, and no skeleton hub (`docs/guidelines/frontend.md` §3). Accessibility is WCAG 2.2 AA with zero axe violations.
- **Before handover** (`docs/guidelines/frontend.md` §8): screenshots of every changed state at 1440, 880 and 390 wide@@IF theme=both@@, in both themes@@ENDIF_INLINE@@, each looked at for overlap, overflow, stray wraps and sideways scroll at 390. Zero axe violations.@@IF shape=app@@ Every repeated list or table has a row-alignment e2e (`web/e2e/rows.spec.ts`).@@ENDIF_INLINE@@
- **Playwright** hits `E2E_BASE_URL`, or `localhost:3000`. In a git worktree, run the worktree's own `next dev` on another port and point `E2E_BASE_URL` at it.
- **Static export:** no route handlers, middleware, Server Actions or request-time APIs. `npm run build` must produce `web/out/`.
- **Logging:** through a `lib/log.ts` facade, never `console`.
