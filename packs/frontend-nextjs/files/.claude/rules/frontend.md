---
paths:
  - "web/**"
---
# Frontend rules (always on in web/)

- **Big UI changes** need an **approved design artifact** first (`docs/guidelines/frontend.md`, design gate).
- **Shared components live in `web/ui/` and nowhere else** (`docs/guidelines/frontend.md` §3). Reuse one before building. A component that a second feature needs moves there. UI libraries (HeroUI, React Aria, lucide, react-hook-form, recharts) are imported only inside `ui/`. Every component there is HeroUI's, plus our house style.
- **Light theme only** (`data-theme="light"`). No dark styles, theme provider or toggle unless the project lead asks.
- **Styling:** `DESIGN.md` tokens only (`web/design-system/tokens.css`), `rem` units.
- **Libraries:** wrapped libraries are imported only from their facade paths (`web/eslint.config.mjs` `FACADES`).
- **Files:** at most 400 lines and one exported component per file. **That includes ported and copy-pasted code.** Split it before committing; never add a blanket disable.
- **States:** every view has a skeleton, an error state and an empty state. The skeleton is `X.skeleton.tsx` next to `X.tsx`: built from `ui/skeleton`, `aria-hidden`, the same footprint, and no skeleton hub (`docs/guidelines/frontend.md` §3). Accessibility is WCAG 2.2 AA with zero axe violations.
- **Static export:** no route handlers, middleware, Server Actions or request-time APIs. `npm run build` must produce `web/out/`.
- **Logging:** through a `lib/log.ts` facade, never `console`.
