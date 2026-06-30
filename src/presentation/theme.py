"""Design tokens and theme helpers for the monochrome dark UI."""

from __future__ import annotations

import customtkinter as ctk

# ── Color tokens ──────────────────────────────────────────────────────────────
BG_MAIN = "#121212"
SURFACE = "#1E1E1E"
TEXT_PRIMARY = "#E0E0E0"
TEXT_SECONDARY = "#9E9E9E"
BORDER = "#2C2C2C"
DISABLED = "#5A5A5A"
HOVER = "#2C2C2C"
ACTIVE = "#333333"
ACCENT = "#3A3A3A"
SIDEBAR_BG = "#181818"
ERROR = "#B0B0B0"

# ── Typography ────────────────────────────────────────────────────────────────
FONT_FAMILY = "Segoe UI"

FONT_H1 = (FONT_FAMILY, 32, "bold")
FONT_H2 = (FONT_FAMILY, 24, "bold")
FONT_H3 = (FONT_FAMILY, 18, "bold")
FONT_BODY = (FONT_FAMILY, 16)
FONT_BODY_BOLD = (FONT_FAMILY, 16, "bold")
FONT_SMALL = (FONT_FAMILY, 13)
FONT_CAPTION = (FONT_FAMILY, 12)

# ── Layout ────────────────────────────────────────────────────────────────────
SIDEBAR_WIDTH = 220
PADDING = 24
PADDING_SM = 12
CORNER_RADIUS = 8
TRANSITION_MS = 30
TRANSITION_STEPS = 5

# ── CustomTkinter global setup ───────────────────────────────────────────────
def apply_global_theme() -> None:
    """Configure CustomTkinter defaults to match the design system."""
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("dark-blue")
    ctk.set_widget_scaling(1.0)
    ctk.set_window_scaling(1.0)


def widget_colors() -> dict[str, str]:
    """Common keyword arguments for CTk widgets."""
    return {
        "fg_color": SURFACE,
        "text_color": TEXT_PRIMARY,
        "border_color": BORDER,
        "border_width": 1,
    }


def entry_colors() -> dict[str, str]:
    return {
        "fg_color": BG_MAIN,
        "text_color": TEXT_PRIMARY,
        "border_color": BORDER,
        "border_width": 1,
        "placeholder_text_color": TEXT_SECONDARY,
    }


def combobox_colors() -> dict[str, str]:
    """CTkComboBox does not support placeholder_text_color (CustomTkinter 6+)."""
    return {
        "fg_color": BG_MAIN,
        "text_color": TEXT_PRIMARY,
        "border_color": BORDER,
        "border_width": 1,
    }


def button_colors(*, primary: bool = False) -> dict[str, str]:
    if primary:
        return {
            "fg_color": ACTIVE,
            "hover_color": HOVER,
            "text_color": TEXT_PRIMARY,
            "border_color": BORDER,
            "border_width": 1,
        }
    return {
        "fg_color": SURFACE,
        "hover_color": HOVER,
        "text_color": TEXT_PRIMARY,
        "border_color": BORDER,
        "border_width": 1,
    }
