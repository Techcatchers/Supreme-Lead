"""Design choices for init_project.py: accent, neutral palette, corners and font, as tokens.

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
    ("neutral", "Neutral palette", {"zinc": "Cool grey", "slate": "Blue-grey", "stone": "Warm grey", "neutral": "Pure grey"}, "zinc"),
    ("corners", "Corners", {"soft": "0.5rem buttons and fields", "sharp": "0.25rem", "round": "0.75rem"}, "soft"),
    ("font", "Font", {"geist": "Geist", "inter": "Inter", "manrope": "Manrope", "dm-sans": "DM Sans"}, "geist"),
]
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


def design_tokens(*, accent: str, neutral: str, corners: str, font: str) -> dict[str, str]:
    """The template tokens for one set of design answers (used by tokens.css, DESIGN.md, the layout)."""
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
    }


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
            failures += [f"{neutral} {accent}: {name}" for name, ok in checks.items() if not ok]
    return failures
