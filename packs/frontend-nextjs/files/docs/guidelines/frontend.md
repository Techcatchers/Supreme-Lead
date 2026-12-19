# Frontend guidelines (Next.js)

These rules always apply. CI and the git hooks enforce them, and the editor shows the same results.

## 1. Stack
The exact versions are locked in `web/package-lock.json`.

| Area | Choice |
|---|---|
| Framework | **Next.js 16** (App Router), **React 19**, **Node 26 LTS** |
| Language | **TypeScript 6.0.x** with `strict`. Not TypeScript 7 yet: typescript-eslint needs a version below 6.1. |
| Components | **HeroUI v3** (built on React Aria, so accessible, and Tailwind v4), wrapped in **`web/ui/`** with our house style (§3) |
| Styling | **Tailwind CSS v4**. The `DESIGN.md` tokens in `web/design-system/tokens.css` also set HeroUI's colours (§2). |
| Lint and format | **ESLint 10** (flat config; `next lint` was removed in Next 16) and **Prettier 3.9** |
| Tests | **Vitest 5** and Testing Library; **Playwright** with `@axe-core/playwright` |
| Hygiene | knip |

**Node** is the Active LTS, pinned to its patch: `.nvmrc`@@IF docker@@ and the image (by tag and digest)@@ENDIF_INLINE@@ name it and `engines` sets it as the minimum, so a Node security release moves them the same day. When the next even major becomes LTS (late October), move `.nvmrc`, `engines`, `@types/node`@@IF docker@@ and `web/Dockerfile`'s image@@ENDIF_INLINE@@ to it in one PR, never an odd major (no LTS).@@IF ci@@ The update bots leave Node majors alone (Dependabot by an ignore, Renovate by its Node versioning).@@ENDIF_INLINE@@

## 2. Design system and the design gate
- **Styling:** tokens only. No raw hex, no px (except 1px hairlines), no ad-hoc fonts. Use `rem` for type and spacing, and `%`, `fr`, `ch`, `min()`, `max()` and `clamp()` for fluid sizes.
@@IF !theme=dark@@
@@IF !theme=both@@
- **Light theme only,** unless the project lead asks for dark:
  - `<html data-theme="light">` and `color-scheme: light`;
  - no `.dark` styles, theme provider, `next-themes` or theme toggle;
  - nothing switches on `prefers-color-scheme`.
@@ENDIF@@
@@ENDIF@@
@@IF theme=dark@@
- **Dark theme only,** unless the project lead asks for light:
  - `<html data-theme="dark">` and `color-scheme: dark`;
  - no light styles, theme provider, `next-themes` or theme toggle;
  - nothing switches on `prefers-color-scheme`.
@@ENDIF@@
@@IF theme=both@@
- **Light and dark themes:**
  - `<html data-theme>` is `light` or `dark`, with `color-scheme` to match. It's set before the first paint, so a page never flashes the other theme.
  - On a first visit the OS preference picks the theme; the user's toggle overrides it, and the choice is remembered. Only that first pick reads `prefers-color-scheme`; components never do.
  - `tokens.css` holds both themes' values. Components use tokens only and never branch on the theme.
  - **Both are tested:** the screen specs run in each theme, with screenshots and axe's contrast check in each (§7).
@@ENDIF@@
- **One set of colours:** `tokens.css` sets HeroUI's base variables (`--accent`, `--surface`, `--danger`, …) from `DESIGN.md`. HeroUI derives its hover and soft shades from them. Change a colour there, never per component.
- **Big UI changes start as a design artifact.** That covers a new screen, a new pattern, a layout change across pages, a new `ui/` component, or a token change.
  1. The `designer` builds a clickable HTML mock with the tokens, in `../@@PROJECT_SLUG@@-notes/design/<YYYY-MM-DD>-<slug>/`, outside the repo. Mocks and their screenshots never go into git.
  2. The designer gives the artifact's `file://` link first, then the options and the questions. A layout change shows its options side by side.
  3. **The project lead approves it.**
  4. Then it's coded to match. Code and PRs name the artifact by its folder name, never by a path.

  Small changes (copy, fixes, spacing within existing patterns) don't need the gate.
@@IF design@@
- **Impeccable runs the gate:**
  1. `/impeccable document` writes `DESIGN.md` from the tokens;
  2. `/impeccable shape` produces the artifact;
  3. `/impeccable critique` and `/impeccable audit` run before approval;
  4. the hook checks every edit;
  5. `/impeccable polish` runs after the build, then a review with `web-design-guidelines`.

  **Our tokens win:** Impeccable can't add fonts, palettes or motion libraries. Commands that push boldness (`bolder`, `overdrive`, `delight`, `animate`) need the project lead's approval.
@@ENDIF@@
- **Assets:** AI-generated or copyright-free only, each listed in `web/ATTRIBUTIONS.md`.

## 3. Structure
```
web/
  app/              # routes only: page, layout, loading, error, not-found
  features/<name>/  # components/ (this feature only), api.ts (typed client), hooks.ts, helpers.ts, *.test.tsx
  ui/               # THE shared components: the design system's facade (below)
  lib/              # non-UI facades: api/, log.ts, query.ts, dates.ts, env.ts
  design-system/    # tokens.css
  e2e/              # Playwright specs; fixtures/ holds the shared checks
```

**Pages** compose and wire data only. Pure logic goes in `helpers.ts`, with unit tests.

### `web/ui/`: every shared component, and nothing else
- **One home.** Every component used in more than one place lives in `web/ui/`. That covers primitives, composed pieces, skeletons (`X.skeleton.tsx` next to `X.tsx`), icons, form controls and charts.
  - No page-local or feature-local copies of modals, badges, cards, chips or skeletons.
  - A feature component that a second feature needs moves to `ui/` **in that same change**.
- **It's the design system's facade.** UI libraries are imported only inside `ui/`: HeroUI (`@heroui/react`, `@heroui/styles`), React Aria, `@internationalized/date`, `lucide-react`, `react-hook-form` and `recharts`. ESLint's `FACADES` enforces this. Features and routes import our components (`@/ui/button`), never the library.
- **Leaf imports, no barrel.** Import from `@/ui/<name>`; don't add an `index.ts`.
- **A component in `ui/` is HeroUI's, plus our house style:**
  - **As is:** a one-line re-export, e.g. `export { Tabs } from "@heroui/react"` in `ui/tabs.tsx`.
  - **House-styled:** HeroUI renders its own classes, and our Tailwind utilities override them (`ui/button.tsx`, `ui/chip.tsx`, `ui/card.tsx`). Today's house style: squarer corners than HeroUI's pills, hairline borders instead of shadows, and a crisp top highlight on solid buttons. Brand it in `ui/`, never at call sites.
  - Use HeroUI's flat part names (`CardHeader`, not `Card.Header`), so Server Components can use them.
  - The wrappers stay thin. HeroUI's own code is in `node_modules` and isn't linted; ours must pass every cap (§4).
- **Light and tokens only.** Every `ui/` component uses the `DESIGN.md` tokens. A new `ui/` component goes through the design gate (§2).
- **`ui/providers.tsx`** wires HeroUI links into the Next.js router. There's no theme provider.
- **Allowed exceptions in `ui/`:**
  - compound components may export their parts from one file (`react/no-multi-comp` is off there);
  - knip treats `ui/` as public API, so unused parts aren't flagged.

### Skeletons and loading states
- **Use a skeleton, not a spinner, wherever the shape is known:**
  - a route's `loading.tsx`;
  - `<Suspense>` fallbacks;
  - a query's pending state.

  Spinners are only for isolated actions, such as a button or an upload.
- **One file per real component:** `X.skeleton.tsx` sits next to `X.tsx` and exports `XSkeleton`. Inline page JSX gets `page.skeleton.tsx` next to the page, and `loading.tsx` renders it.
- **One shared primitive, no skeleton hub.**
  - Every skeleton is built from `ui/skeleton.tsx` (HeroUI's `Skeleton`).
  - Don't create `ui/skeletons/*` or a `Skeletons.tsx` barrel. The markup stays next to the component it mirrors.
- **Scoped names and local constants:**
  - name each one for its component (`OrderTableSkeleton`, not `TableSkeleton`);
  - copying a skeleton to another page is fine;
  - per-page differences (row counts, columns, heights) are constants at the top of the file, not props.
- **Match the real footprint:** use the same wrappers and layout classes as the real component, and take row heights and column counts from it. The page mustn't shift when the data arrives.
- **Accessibility and motion:**
  - `aria-hidden="true"` goes on the skeleton's outer wrapper;
  - the real container carries `aria-busy="true"` while it loads;
  - the shimmer stops under `prefers-reduced-motion`. HeroUI doesn't do this itself, so `globals.css` does it.
- **Pure markup:** no hooks, no data, no `'use client'`.
- **Every view ships its skeleton, error state and empty state** together.

### Patterns
These carry out `DESIGN.md`'s core layout principles.
- **Pickers, menus and choosers** are popovers wrapped in `ui/`, anchored to their trigger. They float over the page and never expand in place to push it down. They filter as you type, take the arrow keys and Enter, close on Esc or a click outside, and return focus to the trigger. Below 55rem they open as a full-width sheet.
- **Times** go through `lib/dates.ts`: a relative time ("3 days ago") in a `<time dateTime>`, with the exact date and time in its `title`. Never render a raw ISO timestamp. A short commit SHA stays as it is.
- **Labels** have no "…": not in buttons, menu items, links or titles, even when they open a dialog ("Assign", not "Assign to…"). Progress text on a busy button ("Saving…") isn't a label and keeps it.
- **Long text** clamps (`line-clamp`, with `text-wrap: pretty`), and the full text stays in the link's name or a `title`. A badge gets its own grid track, so it never wraps alone.
- **A disabled control says why,** beside it.
@@IF shape=app@@
- **Repeated rows** share one grid: each row on the list's tracks (`grid-template-columns: subgrid`, or the same fixed track list on every row), with `minmax(0, 1fr)` and fixed `rem` tracks. An optional cell keeps its track when it's empty. An e2e measures them, on the pattern in `web/e2e/rows.spec.ts` (§7).
- **Tables** right-align numbers in tabular numerals and keep the header row visible as they scroll. A table wider than its container scrolls inside its own box, never the page.
- **Forms** are one column, with labels above fields and errors inline under the field, with an icon.
@@ENDIF@@
@@IF shape=site@@
- **Reading width:** body text runs 45 to 75 characters a line (`max-width: 65ch`). Wider things (tables, code, images) may break out of the column, never the page.
- **Pages:** one `h1`, headings in order with anchors, a skip link to the main content, and underlined links in body text.
- **Images** carry `width` and `height` (or an `aspect-ratio`), so nothing shifts as they load, and alt text.
@@ENDIF@@

## 4. Caps (ESLint errors)

| Rule | Limit |
|---|---|
| `max-lines` per file | 400 |
| `max-lines-per-function` | 80 (warning) |
| `complexity` | 12 (warning) |
| `max-depth` | 4 |
| `max-params` | 3 |
| `react/no-multi-comp` | One exported component per file (compound components in `ui/` excepted) |

**No exemptions for imported code.** The caps apply to every file in `web/`, including:
- code ported from another repo;
- copy-paste kits, whose code lands in our repo.

Only the generated `lib/api/schema.d.ts` is excluded. If imported code breaks a cap, fix it before committing:
- split it into a folder (e.g. `ui/sidebar/`);
- extract helpers;
- or fix the types.

The pre-commit hook and CI block it otherwise.

**Why HeroUI is a package, not a copy-paste kit.** A packaged library's code stays in `node_modules`, so only our thin `ui/` wrappers face the caps. Copy-paste kits put their code in `web/`, where every line must pass.

**Measured on 11 Nov 2026:**
- Untitled UI React failed 32 of 104 files (38 cap breaks).
- shadcn's `sidebar` and `chart` failed too.

**Our own code** may go over a cap only with a reason in a file-level `eslint-disable` comment, plus the reviewer's OK. That's only when splitting would fragment one JSX tree; it never applies to imported code.

## 5. Next.js practices (static export)
The site is a **static export** (`output: "export"`). `next build` writes `web/out/`, which is served from object storage behind a CDN. **There is no Next.js server anywhere** except `next dev`.
- **Not available:** route handlers, middleware, Server Actions, `'use cache'`, request-time `cookies()`/`headers()`, `next/image` optimisation (`images.unoptimized`), and dynamic segments without `generateStaticParams`. `next build` fails on most of them; review catches the rest.
- **Rendering:**
  - Server Components render once, at build time, for the static shell.
  - Anything user-scoped is a client component that loads from the API.
  - Every route segment gets `loading.tsx`, `error.tsx` and `not-found.tsx` (exported as `404.html`).
- **Runtime IDs** go in the query string (`/orders/?id=123`, read with `useSearchParams` inside `<Suspense>`), not in a dynamic segment.
- **Same origin:** the browser calls `/api/*` on the site's own origin. In the cloud the CDN routes it to the API; locally `next dev` proxies it (`next.config.ts`), so cookies work without CORS.
- **No waterfalls:**
  - start independent queries together;
  - hoist queries as high as you can, and prefetch on intent;
  - stream with `<Suspense>`;
  - never fetch in a chain of child components.
- **Bundle:**
  - import from leaf modules;
  - load heavy widgets with `next/dynamic`;
  - check first-load JS per route on every `next build`. A rise of more than 10% needs a reason in the PR.
- **Data and caching:**
  - **Mutations** go to the backend API.
  - **The CDN caches only the static files:** HTML is published with `Cache-Control: no-cache`, and `_next/static/*` is content-hashed. API responses are never cached.
- **Environment:** only `NEXT_PUBLIC_*` values exist, and they're inlined at build time. Secrets never reach the site.
- **Security:**
  - `react/no-danger` is an error;
  - sanitise rendered Markdown;
  - security headers and the CSP are set on the CDN (Terraform), because `next.config.ts` headers don't apply to an export.
- **Agent guidance:** from Next.js 16.3, `next dev` writes a managed block into `AGENTS.md`. Commit it, and keep our rules outside its markers.

## 6. Facades (zero direct dependencies)
- **Allowed everywhere:** React, Next.js and zod.
- **Everything else** is imported only from its facade path. ESLint's `no-restricted-imports` enforces this, and `FACADES` in `eslint.config.mjs` lists the paths.
- **The API client:** types are generated from the backend's OpenAPI spec, and features call a typed facade, never `fetch` directly.

## 7. Testing
| Layer | Rules |
|---|---|
| **Unit and component** | Tests sit next to the code (`*.test.tsx`). Query by role or label; use `data-testid` only when there's no accessible handle. Mock the API with MSW. |
| **End to end** | One Playwright spec per user flow. **Zero axe violations,** through `noAxeViolations` (`web/e2e/fixtures/shots.ts`). `trace: 'on-first-retry'`. |
| **Screens** | `runShots` (`web/e2e/fixtures/shots.ts`) renders each state of a view (loading, empty, error, done) at 1440, 880 and 390 wide@@IF theme=both@@, in both themes@@ENDIF_INLINE@@. Each passes axe at 0 and doesn't scroll sideways at 390. `SHOTS_DIR=../@@PROJECT_SLUG@@-notes/shots` saves the screenshots, outside the repo. |
@@IF shape=app@@
| **Row alignment** | Every repeated list or table has an e2e that checks each cell starts at the same x on every row, at each width, with one row missing an optional value. Copy the pattern in `web/e2e/rows.spec.ts`. |
@@ENDIF@@
| **Flakiness** | No fixed sleeps: use web-first assertions. A test that's flaky twice is quarantined with a ticket, never retried until it passes. |

**Where Playwright points.** There's no `webServer`: the specs hit `E2E_BASE_URL`, or `http://localhost:3000` (`npm run dev`@@IF docker@@, or the compose `web` service, which serves the checkout that ran `make up`@@ENDIF_INLINE@@). In a git worktree, start the worktree's own `npx next dev -p <port>` and set `E2E_BASE_URL=http://localhost:<port>`, or the run tests another checkout's screens.

## 8. UI quality gates
Every UI change passes these before handover, small ones too. The design gate (§2) decides whether a change needs an artifact; these apply either way, to the artifact and to the build. `docs/SELF_REVIEW.md` records each as ✓, n/a or ✗.

| Gate | Passes when |
|---|---|
| **Looked at** | Screenshots of every changed state at 1440, 880 (55rem) and 390 wide@@IF theme=both@@, in both themes@@ENDIF_INLINE@@, and someone looked at each one: no overlap, overflow, clipping or stray wraps, and no sideways scroll at 390. Only a box built to scroll may, such as a wide table or a code view. |
| **States** | Every new view has a skeleton, an error state and an empty state, and each was shot. |
@@IF shape=app@@
| **Edges measured** | Every repeated list or table has a row-alignment e2e (§7). |
@@ENDIF@@
| **No shift** | Switching tabs or states (loading, empty, error, done) moves nothing outside the changed content. |
| **Layout principles** | The change meets `DESIGN.md`'s core layout principles and its Do's and Don'ts. A principle that had to bend is named in the handover, with the project lead's OK. |
@@IF design@@
| **Impeccable** | `/impeccable critique` and `/impeccable audit` ran on the changed screens, and every finding, the hook's too, is fixed or ignored with a reason. |
@@ENDIF@@
| **axe at 0** | Zero axe violations (WCAG 2.2 A and AA) on every changed state; keyboard paths and focus checked. |
| **New marks** | Each new badge, chip or tag has a reason in the PR: the exception it marks. A mark that would show on most rows doesn't ship. |

## 9. React rules
- Don't copy derived values into state, and don't use effects to sync state that can be computed.
- Memoise (`memo`, `useMemo`, `useCallback`) only for a measured re-render problem.
- Use stable keys, never the array index, for a list that changes.
- Don't pass props down more than two levels. Use a feature-scoped context.
- **Accessibility:** WCAG 2.2 AA. Every control is reachable by keyboard and has a visible focus ring; live updates use `aria-live="polite"`; `prefers-reduced-motion` is respected; contrast comes from the tokens.
