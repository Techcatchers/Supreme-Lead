"""Design choices for init_project.py: accent, neutral palette, corners, font and the style
(theme, density, tone, shape), as tokens.

Standard library only. Every text colour is pushed to at least 4.5:1, and every border and focus
ring to at least 3:1, against the surfaces it sits on (WCAG 2.2 AA). So a generated DESIGN.md and
tokens.css never ship failing contrast, whatever accent the user picks.
"""

from __future__ import annotations

import re

HEX = re.compile(r"^#[0-9a-fA-F]{6}$")
WHITE, BLACK = "#ffffff", "#000000"

# Tailwind's neutral scales: 50, 100, 200, 500, 600, 900.
NEUTRALS = {
    "zinc": ("#fafafa", "#f4f4f5", "#e4e4e7", "#71717a", "#52525b", "#18181b"),
    "slate": ("#f8fafc", "#f1f5f9", "#e2e8f0", "#64748b", "#475569", "#0f172a"),
    "stone": ("#fafaf9", "#f5f5f4", "#e7e5e4", "#78716c", "#57534e", "#1c1917"),
    "neutral": ("#fafafa", "#f5f5f5", "#e5e5e5", "#737373", "#525252", "#171717"),
}
# The same scales' dark end, for a dark theme: 950, 900, 800, 700, 400, 300, 100.
NEUTRALS_DARK = {
    "zinc": ("#09090b", "#18181b", "#27272a", "#3f3f46", "#a1a1aa", "#d4d4d8", "#f4f4f5"),
    "slate": ("#020617", "#0f172a", "#1e293b", "#334155", "#94a3b8", "#cbd5e1", "#f1f5f9"),
    "stone": ("#0c0a09", "#1c1917", "#292524", "#44403c", "#a8a29e", "#d6d3d1", "#f5f5f4"),
    "neutral": ("#0a0a0a", "#171717", "#262626", "#404040", "#a3a3a3", "#d4d4d4", "#f5f5f5"),
}
CORNERS = {  # sm, md, lg
    "soft": ("0.375rem", "0.5rem", "0.75rem"),
    "sharp": ("0.125rem", "0.25rem", "0.375rem"),
    "round": ("0.5rem", "0.75rem", "1rem"),
}
FONTS = {  # next/font/google export, display name, source, author. All SIL OFL 1.1, all variable.
    "geist": ("Geist", "Geist", "https://vercel.com/font", "Vercel"),
    "inter": ("Inter", "Inter", "https://rsms.me/inter/", "Rasmus Andersson"),
    "manrope": ("Manrope", "Manrope", "https://manropefont.com", "Mikhail Sharanda"),
    "dm-sans": ("DM_Sans", "DM Sans", "https://fonts.google.com/specimen/DM+Sans", "Colophon Foundry"),
}

QUESTIONS = [  # (key, question, options, default); the accent is asked separately (free hex)
    (
        "neutral",
        "Neutral palette",
        {"zinc": "Cool grey", "slate": "Blue-grey", "stone": "Warm grey", "neutral": "Pure grey"},
        "zinc",
    ),
    ("corners", "Corners", {"soft": "0.5rem buttons and fields", "sharp": "0.25rem", "round": "0.75rem"}, "soft"),
    ("font", "Font", {"geist": "Geist", "inter": "Inter", "manrope": "Manrope", "dm-sans": "DM Sans"}, "geist"),
    # The style, decided at project start: DESIGN.md's "Decided at project start" and the frontend rules follow it.
    (
        "theme",
        "Theme",
        {"light": "Light only", "dark": "Dark only", "both": "Light and dark, with a toggle (the OS picks first)"},
        "light",
    ),
    (
        "density",
        "Density",
        {"comfortable": "Roomier rows and controls", "compact": "Tighter rows, for data-heavy screens"},
        "comfortable",
    ),
    (
        "tone",
        "Tone",
        {
            "quiet": "Quiet and professional: one emphasis per row, muted chips",
            "expressive": "Expressive: bolder colour and type, more motion",
        },
        "quiet",
    ),
    (
        "shape",
        "App shape",
        {"app": "A data app: tables, forms, dashboards", "site": "A content site: pages and reading"},
        "app",
    ),
]
STYLE = ("theme", "density", "tone", "shape")
DEFAULT_ACCENT = "#2563eb"


def _rgb(color: str) -> tuple[int, int, int]:
    return int(color[1:3], 16), int(color[3:5], 16), int(color[5:7], 16)


def mix(a: str, b: str, amount: float) -> str:
    """``a`` moved ``amount`` (0..1) of the way to ``b``, in sRGB."""
    channels = (x + (y - x) * amount for x, y in zip(_rgb(a), _rgb(b), strict=True))
    return "#" + "".join(f"{round(c):02x}" for c in channels)


def _luminance(color: str) -> float:
    def linear(c: int) -> float:
        s = c / 255
        return s / 12.92 if s <= 0.04045 else ((s + 0.055) / 1.055) ** 2.4

    r, g, b = (linear(c) for c in _rgb(color))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a: str, b: str) -> float:
    high, low = sorted((_luminance(a), _luminance(b)), reverse=True)
    return (high + 0.05) / (low + 0.05)


def reach(color: str, backgrounds: tuple[str, ...], target: float, toward: str = BLACK) -> str:
    """``color``, moved toward ``toward`` in 2% steps until it reaches ``target`` on every background."""
    for step in range(51):
        candidate = mix(color, toward, step / 50)
        if all(contrast(candidate, bg) >= target for bg in backgrounds):
            return candidate
    return toward


def dark_tokens(accent: str, neutral: str) -> dict[str, str]:
    """The dark theme's colours, under the same guarantees as the light ones: text 4.5:1 and borders
    and the focus ring 3:1 on every dark surface, and the text on the accent 4.5:1."""
    d950, d900, d800, d700, d400, d300, d100 = NEUTRALS_DARK[neutral]
    surfaces = (d950, d900, d800)
    on_accent = next(
        (c for c in (WHITE, d950, BLACK) if contrast(c, accent) >= 4.5),
        WHITE if contrast(WHITE, accent) > contrast(BLACK, accent) else BLACK,
    )
    return {
        "DARK_BACKGROUND": d950,
        "DARK_SURFACE": d900,
        "DARK_SURFACE_MUTED": d800,
        "DARK_HAIRLINE": d700,
        "DARK_BORDER_STRONG": reach(d400, surfaces, 3.0, toward=d100),
        "DARK_INK": d100,
        "DARK_INK_MUTED": reach(d300, surfaces, 4.5, toward=WHITE),
        "DARK_INK_SUBTLE": reach(d400, surfaces, 4.5, toward=WHITE),
        "DARK_ACCENT_FG": on_accent,
        "DARK_ACCENT_STRONG": mix(accent, WHITE, 0.15),
        "DARK_ACCENT_TINT": mix(accent, d950, 0.8),
        "DARK_FOCUS": reach(accent, surfaces, 3.0, toward=WHITE),
    }


def design_tokens(*, accent: str, neutral: str, corners: str, font: str) -> dict[str, str]:
    """The template tokens for one set of design answers (used by tokens.css, DESIGN.md, the layout).
    The dark ones are always there; only a dark or two-theme project's tokens.css uses them."""
    s50, s100, s200, s500, s600, s900 = NEUTRALS[neutral]
    surfaces = (WHITE, s50, s100)
    accent = accent.lower()
    on_accent = next((c for c in (WHITE, s900, BLACK) if contrast(c, accent) >= 4.5), BLACK)
    sm, md, lg = CORNERS[corners]
    font_import, font_name, font_url, font_author = FONTS[font]
    return {
        "ACCENT": accent,
        "ACCENT_STRONG": mix(accent, BLACK, 0.15),
        "ACCENT_TINT": mix(accent, WHITE, 0.9),
        "ACCENT_FG": on_accent,
        "FOCUS": reach(accent, (WHITE,), 3.0),
        "SURFACE": s50,
        "SURFACE_MUTED": s100,
        "HAIRLINE": s200,
        "BORDER_STRONG": reach(s500, surfaces, 3.0, toward=s900),
        "INK": s900,
        "INK_MUTED": reach(s600, surfaces, 4.5, toward=s900),
        "INK_SUBTLE": reach(s500, surfaces, 4.5, toward=s900),
        "RADIUS_SM": sm,
        "RADIUS_MD": md,
        "RADIUS_LG": lg,
        "FONT_IMPORT": font_import,
        "FONT_NAME": font_name,
        "FONT_URL": font_url,
        "FONT_AUTHOR": font_author,
    } | dark_tokens(accent, neutral)


def selfcheck() -> list[str]:
    """Contrast guarantees across every palette and some hard accents; returns the failures."""
    failures = []
    for neutral in NEUTRALS:
        for accent in (DEFAULT_ACCENT, "#f59e0b", "#a3e635", "#7c3aed", "#000000", "#ffffff"):
            t = design_tokens(accent=accent, neutral=neutral, corners="soft", font="geist")
            surfaces = (WHITE, t["SURFACE"], t["SURFACE_MUTED"])
            checks = {
                "ink-muted": all(contrast(t["INK_MUTED"], s) >= 4.5 for s in surfaces),
                "ink-subtle": all(contrast(t["INK_SUBTLE"], s) >= 4.5 for s in surfaces),
                "border-strong": all(contrast(t["BORDER_STRONG"], s) >= 3.0 for s in surfaces),
                "on-accent": contrast(t["ACCENT_FG"], t["ACCENT"]) >= 4.5,
                "focus": contrast(t["FOCUS"], WHITE) >= 3.0,
            }
            dark = (t["DARK_BACKGROUND"], t["DARK_SURFACE"], t["DARK_SURFACE_MUTED"])
            checks |= {
                "dark ink-muted": all(contrast(t["DARK_INK_MUTED"], s) >= 4.5 for s in dark),
                "dark ink-subtle": all(contrast(t["DARK_INK_SUBTLE"], s) >= 4.5 for s in dark),
                "dark ink": all(contrast(t["DARK_INK"], s) >= 4.5 for s in dark),
                "dark border-strong": all(contrast(t["DARK_BORDER_STRONG"], s) >= 3.0 for s in dark),
                "dark on-accent": contrast(t["DARK_ACCENT_FG"], t["ACCENT"]) >= 4.5,
                "dark focus": all(contrast(t["DARK_FOCUS"], s) >= 3.0 for s in dark),
            }
            failures += [f"{neutral} {accent}: {name}" for name, ok in checks.items() if not ok]
    return failures
