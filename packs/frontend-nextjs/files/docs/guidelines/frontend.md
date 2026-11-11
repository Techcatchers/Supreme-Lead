# Frontend guidelines (Next.js)

These rules always apply. CI and the git hooks enforce them, and the editor shows the same results.

## 1. Stack
The exact versions are locked in `web/package-lock.json`.

| Area | Choice |
|---|---|
| Framework | **Next.js 16** (App Router), **React 19**, **Node 24 LTS** |
| Language | **TypeScript 6.0.x** with `strict`. Not TypeScript 7 yet: typescript-eslint needs a version below 6.1. |
| Components | **HeroUI v3** (built on React Aria, so accessible, and Tailwind v4), wrapped in **`web/ui/`** with our house style (§3) |
| Styling | **Tailwind CSS v4**. The `DESIGN.md` tokens in `web/design-system/tokens.css` also set HeroUI's colours (§2). |
| Lint and format | **ESLint 10** (flat config; `next lint` was removed in Next 16) and **Prettier 3.9** |
| Tests | **Vitest 5** and Testing Library; **Playwright** with `@axe-core/playwright` |
| Hygiene | knip |

## 2. Design system and the design gate
- **Styling:** tokens only. No raw hex, no px (except 1px hairlines), no ad-hoc fonts. Use `rem` for type and spacing.
- **Light theme only,** unless the project lead asks for dark:
  - `<html data-theme="light">`;
  - no `.dark` styles, theme provider, `next-themes` or theme toggle;
  - nothing switches on `prefers-color-scheme`.
- **One set of colours:** `tokens.css` sets HeroUI's base variables (`--accent`, `--surface`, `--danger`, …) from `DESIGN.md`. HeroUI derives its hover and soft shades from them. Change a colour there, never per component.
- **Big UI changes start as a design artifact.** That covers a new screen, a new pattern, a layout change across pages, a new `ui/` component, or a token change.
  1. The `designer` builds an HTML mock in `docs/design/` using the tokens.
  2. **The project lead approves it.**
  3. Then it's coded.

  Small changes (copy, fixes, spacing within existing patterns) don't need the gate.
@@IF design@@
- **Impeccable runs the gate:**
  1. `/impeccable document` writes `DESIGN.md` from the tokens;
  2. `/impeccable shape` produces the artifact;
  3. `/impeccable critique` and `/impeccable audit` run before approval;
  4. the hook checks every edit;
  5. `/impeccable polish` runs after the build.

  **Our tokens win:** Impeccable can't add fonts, palettes or motion libraries.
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
  e2e/              # Playwright specs
```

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
  - prefetch on intent;
  - stream with `<Suspense>`.
- **Bundle:**
  - import from leaf modules;
  - load heavy widgets with `next/dynamic`;
  - check first-load JS per route on every `next build`.
- **Data and caching:**
  - **Mutations** go to the backend API.
  - **The CDN caches only the static files:** HTML is published with `Cache-Control: no-cache`, and `_next/static/*` is content-hashed. API responses are never cached.
- **Environment:** only `NEXT_PUBLIC_*` values exist, and they're inlined at build time. Secrets never reach the site.
- **Security:**
  - `react/no-danger` is an error;
  - sanitise rendered Markdown;
  - security headers and the CSP are set on the CDN (Terraform), because `next.config.ts` headers don't apply to an export.

## 6. Facades (zero direct dependencies)
- **Allowed everywhere:** React, Next.js and zod.
- **Everything else** is imported only from its facade path. ESLint's `no-restricted-imports` enforces this, and `FACADES` in `eslint.config.mjs` lists the paths.
- **The API client:** types are generated from the backend's OpenAPI spec, and features call a typed facade, never `fetch` directly.

## 7. Testing
| Layer | Rules |
|---|---|
| **Unit and component** | Tests sit next to the code (`*.test.tsx`). Query by role or label. Mock the API with MSW. |
| **End to end** | One Playwright spec per user flow. **Zero axe violations.** `trace: 'on-first-retry'`. |
| **Flakiness** | No fixed sleeps. A test that's flaky twice is quarantined with a ticket. |
