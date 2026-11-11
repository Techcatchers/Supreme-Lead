---
name: @@PROJECT_NAME@@
description: "Design system v0 seed (PROPOSAL, pending approval). A light, minimal default to refine."
colors:
  canvas: "#FFFFFF"
  surface: "#FAFAFA"
  surface-muted: "#F4F4F5"
  hairline: "#E4E4E7"
  border-strong: "#84848C"
  ink: "#18181B"
  ink-muted: "#52525B"
  ink-subtle: "#68686F"
  accent: "#2563EB"
  accent-strong: "#1D4ED8"
  accent-tint: "#EFF6FF"
  success: "#15803D"
  warning: "#B45309"
  danger: "#B91C1C"
typography:
  display:
    fontFamily: "Geist, ui-sans-serif, system-ui, sans-serif"
    fontSize: "1.75rem"
    fontWeight: 600
    lineHeight: 1.2
  headline:
    fontFamily: "Geist, ui-sans-serif, system-ui, sans-serif"
    fontSize: "1.25rem"
    fontWeight: 600
    lineHeight: 1.3
  title:
    fontFamily: "Geist, ui-sans-serif, system-ui, sans-serif"
    fontSize: "1rem"
    fontWeight: 600
    lineHeight: 1.4
  body:
    fontFamily: "Geist, ui-sans-serif, system-ui, sans-serif"
    fontSize: "0.875rem"
    fontWeight: 400
    lineHeight: 1.5
  meta:
    fontFamily: "Geist, ui-sans-serif, system-ui, sans-serif"
    fontSize: "0.75rem"
    fontWeight: 400
    lineHeight: 1.4
rounded:
  sm: "0.375rem"
  md: "0.5rem"
  lg: "0.75rem"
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
    textColor: "{colors.canvas}"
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

> **Status:** v0 **seed**, a proposal for the design gate. It's mirrored in `web/design-system/tokens.css`. Every text token reaches at least 4.5:1 contrast on canvas, surface and surface-muted, and `border-strong` reaches at least 3.38:1. Refine it with the `designer`, then run `/impeccable document` once there are screens.

## Overview
**Creative North Star:** ⟨name one with the designer⟩. Light, minimal and calm: a white canvas, neutral greys and **one** accent, flat by default, with Geist type.

## Colors
- **Accent** (#2563EB): interaction and selection only.
- **Neutrals:** canvas, surface, surface-muted, hairline and border-strong; ink, ink-muted and ink-subtle for text.
- **Status** (success, warning, danger): reserved for state, and always shown with an icon and a label.

**The One Accent Rule.** The accent covers at most about 10% of any screen.

## Typography
Geist throughout.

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
