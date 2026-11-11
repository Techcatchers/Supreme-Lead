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
**Creative North Star:** ⟨name one with the designer⟩. Light, minimal and calm: a white canvas, neutral greys and **one** accent, flat by default, with @@FONT_NAME@@ type.

## Colors
- **Accent** (#2563EB): interaction and selection only.
- **Neutrals:** canvas, surface, surface-muted, hairline and border-strong; ink, ink-muted and ink-subtle for text.
- **Status** (success, warning, danger): reserved for state, and always shown with an icon and a label.

**The One Accent Rule.** The accent covers at most about 10% of any screen.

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
