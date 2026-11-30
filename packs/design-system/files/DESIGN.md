---
name: @@PROJECT_NAME@@
description: "Design system v0 seed (PROPOSAL, pending approval). A light, minimal default to refine."
colors:
  canvas: "#FFFFFF"
  surface: "@@SURFACE@@"
  surface-muted: "@@SURFACE_MUTED@@"
  hairline: "@@HAIRLINE@@"
  border-strong: "@@BORDER_STRONG@@"
  ink: "@@INK@@"
  ink-muted: "@@INK_MUTED@@"
  ink-subtle: "@@INK_SUBTLE@@"
  accent: "@@ACCENT@@"
  accent-strong: "@@ACCENT_STRONG@@"
  accent-tint: "@@ACCENT_TINT@@"
  success: "#15803D"
  warning: "#B45309"
  danger: "#B91C1C"
typography:
  display:
    fontFamily: "@@FONT_NAME@@, ui-sans-serif, system-ui, sans-serif"
    fontSize: "1.75rem"
    fontWeight: 600
    lineHeight: 1.2
  headline:
    fontFamily: "@@FONT_NAME@@, ui-sans-serif, system-ui, sans-serif"
    fontSize: "1.25rem"
    fontWeight: 600
    lineHeight: 1.3
  title:
    fontFamily: "@@FONT_NAME@@, ui-sans-serif, system-ui, sans-serif"
    fontSize: "1rem"
    fontWeight: 600
    lineHeight: 1.4
  body:
    fontFamily: "@@FONT_NAME@@, ui-sans-serif, system-ui, sans-serif"
    fontSize: "0.875rem"
    fontWeight: 400
    lineHeight: 1.5
  meta:
    fontFamily: "@@FONT_NAME@@, ui-sans-serif, system-ui, sans-serif"
    fontSize: "0.75rem"
    fontWeight: 400
    lineHeight: 1.4
rounded:
  sm: "@@RADIUS_SM@@"
  md: "@@RADIUS_MD@@"
  lg: "@@RADIUS_LG@@"
  full: "9999px"
spacing:
  "1": "0.25rem"
  "2": "0.5rem"
  "4": "1rem"
  "6": "1.5rem"
  "8": "2rem"
components:
  button-primary:
    backgroundColor: "{colors.accent}"
    textColor: "@@ACCENT_FG@@"
    rounded: "{rounded.md}"
    padding: "0.5rem 0.875rem"
  button-primary-hover:
    backgroundColor: "{colors.accent-strong}"
  card:
    backgroundColor: "{colors.canvas}"
    textColor: "{colors.ink}"
    rounded: "{rounded.md}"
    padding: "1rem 1.25rem"
---

# Design System: @@PROJECT_NAME@@

> **Status:** v0 **seed**, a proposal for the design gate. @@IF frontend=nextjs@@It's mirrored in `web/design-system/tokens.css`. @@ENDIF_INLINE@@Every text token reaches at least 4.5:1 contrast on canvas, surface and surface-muted; `border-strong` and the focus ring reach at least 3:1; the text on the accent reaches 4.5:1. `init_project.py` computed and checked these from the answers given at setup. Refine it with the `designer`@@IF design@@, then run `/impeccable document` once there are screens@@ENDIF_INLINE@@.

## Overview
**Creative North Star:** ⟨name one with the designer⟩. Neutral greys and **one** accent, flat by default, with @@FONT_NAME@@ type. The theme, density, tone and shape were chosen at project start (below).

## Decided at project start
These were chosen when the project was created. Changing one later is a big UI change, through the design gate.

### Theme
@@IF !theme=dark@@
@@IF !theme=both@@
**Light.** One light theme. There are no dark styles and no toggle, and nothing follows the OS preference.
@@ENDIF@@
@@ENDIF@@
@@IF theme=dark@@
**Dark.** One dark theme. The canvas is near-black, not pure black, and a raised layer is lighter than the one below it. There are no light styles and no toggle, and nothing follows the OS preference.
@@ENDIF@@
@@IF theme=both@@
**Light and dark.** The OS preference sets the theme on a first visit; the user's toggle overrides it, and the choice is remembered. Every colour token has a value in each theme, and components use tokens only. Contrast holds in each theme (text 4.5:1, borders and the focus ring 3:1). Design artifacts show both themes, and screenshots and axe run in both.
@@ENDIF@@

### Density
@@IF density=comfortable@@
**Comfortable,** for people who visit now and then. List and table rows are at least 2.75rem high, with 1.5rem between sections and 1rem inside a container. A view leads with one main task, and detail sits one step away.
@@ENDIF@@
@@IF density=compact@@
**Compact,** for people who work in it all day. Rows are about 2.25rem high, with 1rem between sections and 0.5rem inside a container. Tables show more columns before they scroll. Controls keep their size, and phone targets stay 2.75rem.
@@ENDIF@@

### Tone
@@IF tone=quiet@@
**Quiet.** A row carries one emphasis at most. Badges and chips are muted (a tint with ink text), and status colour goes on the status alone. The accent covers at most about 10% of a screen. Motion is functional only: hover, focus and a layer opening, in 200ms or less.
@@ENDIF@@
@@IF tone=expressive@@
**Expressive.** Bolder colour and type: the accent may fill larger areas (a header band, a selected row), headings may use the larger type roles, and badges may be filled. A row carries two emphases at most. State changes animate (a panel opening, a row added), in 300ms or less. It stays accessible: one accent, text on any fill at 4.5:1, never colour alone, and every animation stops under `prefers-reduced-motion`.
@@ENDIF@@

### Shape
@@IF shape=app@@
**App:** tables, forms and dashboards, in the app shell. Repeated rows sit on a shared grid, and an e2e checks they line up. Tables right-align numbers and keep the header row visible as they scroll; a table wider than the screen scrolls inside its own box. Forms are one column, with labels above fields and errors inline under them.
@@ENDIF@@
@@IF shape=site@@
**Site:** pages and reading. Body text runs 45 to 75 characters a line, in a single centred column; tables, code and images may be wider than the text, never the page. Each page has one `h1` and headings in order, with anchors. Links in body text are underlined. Images keep their space while they load.
@@ENDIF@@

## Core layout principles
These hold on every screen, in every design artifact and in every build. A component spec that breaks one is a bug in the spec: fix the spec, don't follow it. The self-review checks them before every handover.

**1. Align to a shared grid.** Repeated rows share one set of columns, so each cell starts at the same x on every row. Edges are measured, not eyeballed.
- **Do:** put one grid on the list and each row on its tracks (subgrid, or the same fixed track list on every row), with a flexible main column and fixed `rem` tracks for short cells. Start a page's content on its heading's left edge.
- **Don't:** size a repeated row's columns to its content, so the total or the status starts at a different x on each row.
@@IF shape=app@@
@@IF frontend=nextjs@@
- **Check:** an e2e measures the edges at each width, with an optional value missing (`web/e2e/rows.spec.ts`).
@@ENDIF@@
@@ENDIF@@

**2. One primary action per view, within reach.** A view has at most one primary button, and its next step shows without scrolling.
- **Do:** put the next step where it shows without scrolling, named for what it does ("Send the invoice").
- **Don't:** leave the next step at the bottom of a long page, or show two primary buttons in one view.

**3. Quiet by default.** Mark only the exception. What's true of most rows is the default and gets no mark. The tone (above) sets how many marks a row may carry.
- **Do:** mark the one overdue invoice, and leave the paid ones plain.
- **Don't:** repeat a badge on most rows, or stack marks on one row. A new badge needs a reason: the exception it marks.

**4. The title first.** The title leads. Metadata is quieter, kept together, and ordered by what the reader acts on.
- **Do:** "Order 1042", then "Due tomorrow · 3 items" under it.
- **Don't:** let metadata outweigh the title, or scatter it across lines and columns.

**5. No layout shift.** Nothing moves when the tab, the state or the data changes. Skeletons match the real layout.
- **Do:** give an optional cell in a repeated row a fixed track, so a row without that value keeps its columns. Keep a page's header at one width on every tab.
- **Don't:** widen the page per tab, or drop a missing value so the rest of the row slides over.

**6. Space follows content.** One-off layouts (a form, a card grid) hold no empty tracks and use the width they have. In repeated rows, principle 5 wins: an empty cell keeps its width.

**7. Clamp long text; never wrap a short mark alone.** Test with the longest real strings, at every width.
- **Do:** clamp a long title to a set number of lines, with the full text in the link's name or a tooltip. Give a badge a track of its own.
- **Don't:** let a badge wrap onto a line of its own, or let text push a fixed column. A separator (`·`) never starts or ends a line, and a relative time ("6 days ago") never breaks inside.

**8. One component per pattern.** The same thing looks and lines up the same everywhere. A pattern used twice is a shared component@@IF frontend=nextjs@@ in `web/ui/`@@ENDIF_INLINE@@, never a page-local copy with its own spacing.

**9. Plain, specific copy.** A label names the outcome in the user's words ("Send the invoice", not "Submit").
- **No "…" in labels:** not in buttons, menu items, links or titles, even when they open a dialog ("Assign", not "Assign to…"). A label that names its target is fine ("Assign to Ana"). Progress text on a busy button ("Saving…") isn't a label and keeps it.
- **Relative times:** "3 days ago", with the exact date and time on hover. Never show a raw ISO timestamp. A short commit SHA stays as it is, and a clock time is fine for today's events.
- A disabled control says why, beside it. Don't add a hint nobody needs.

**10. Float, don't push.** Pickers, menus and choosers are popovers anchored to their trigger. They float over the page and never expand in place to push it down. Below 55rem they become full-width sheets.
- **Do:** filter as you type, with arrow keys and Enter; close on Esc or a click outside, and return focus to the trigger.
- **Don't:** expand a chooser in place. In-place expansion is only for revealing content (Show all, a preview) and for confirming in place.

**11. One edge per layer.** A layer takes a border or a shadow, never both. **Elevation & Depth** says which.

**12. Accessible and responsive.** WCAG 2.2 AA throughout. A component reflows on its container's width, not the viewport's.
- **Do:** give fields and secondary buttons a 3:1 boundary, and make phone targets at least 2.75rem.
- **Don't:** let the page scroll sideways at 390px wide. Only a box built to scroll may, such as a wide table or a code view.

## Colors
- **Accent** (@@ACCENT@@): interaction and selection@@IF tone=expressive@@, plus the larger areas the tone allows@@ENDIF_INLINE@@.
- **Neutrals:** canvas, surface, surface-muted, hairline and border-strong; ink, ink-muted and ink-subtle for text.
- **Status** (success, warning, danger): reserved for state, and always shown with an icon and a label.

**The One Accent Rule.** There's one accent. The tone (**Decided at project start**) sets how much of a screen it may cover.

## Typography
@@FONT_NAME@@ throughout.

| Role | Size |
|---|---|
| Display | 1.75rem |
| Headline | 1.25rem |
| Title | 1rem |
| Body | 0.875rem |
| Meta | 0.75rem |

Money and counts use tabular numerals.

## Layout
- **Widths:** single centred columns of 48rem; app shell 80rem.
- **Spacing:** a 0.25rem base.
- **Breakpoints:** 40rem, 55rem and 80rem.

## Elevation & Depth
**Flat by default.** Use hairlines and tonal layering. Shadows only for floating layers: `0 8px 24px rgb(0 0 0 / 0.08)`.

## Shapes
- **Radius:** 0.5rem by default; full rounding for chips.
- **Borders:** 1px only.
- **Focus:** a 2px accent ring with a 2px offset.

## Do's and Don'ts
- **Do** give every view a skeleton, an error state and an empty state, and respect reduced motion.
- **Don't** use gradient text, glow shadows, nested cards, ALL-CAPS eyebrows, coloured side borders, entrance animations on app screens, or colour alone.
