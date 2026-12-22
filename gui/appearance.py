"""Apply VERRAL appearance preferences."""

import customtkinter as ctk
from gui.team_theme import apply_team_theme

from config.settings_manager import load_settings_strict


def apply_appearance(settings, root=None):

    theme = settings["appearance"]["theme"]

    if theme not in ("dark", "light", "system"):
        raise ValueError("Invalid appearance theme")

    ctk.set_appearance_mode(theme)
    apply_team_theme(
        settings["appearance"].get("color_scheme", "blue"),
        root=root
    )

    return theme


def apply_saved_appearance():

    try:
        settings = load_settings_strict()
    except (OSError, ValueError):
        settings = {"appearance": {"theme": "dark"}}

    return apply_appearance(settings)
