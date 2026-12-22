"""VERRAL team-themed workstation appearance."""

from pathlib import Path
from copy import deepcopy
from tkinter import TclError

from gui.team_colors import ACCENT_FIELDS, PALETTES

import customtkinter as ctk


TEAM_LABELS = {
    "red": "Red Team",
    "blue": "Blue Team",
    "purple": "Purple Team"
}

THEME_DIRECTORY = Path(__file__).resolve().parent / "themes"

DEFAULT_TEAM = "blue"


def team_label(team):

    if team not in TEAM_LABELS:
        raise ValueError("Unknown team color scheme")

    return TEAM_LABELS[team]


def team_value(label):

    for value, name in TEAM_LABELS.items():

        if label == name:
            return value

    raise ValueError("Unknown team color scheme")


def normalize_color(value):

    if isinstance(value, (list, tuple)):
        return tuple(value)

    return value


def repaint_default_accents(root, previous, updated):

    count = 0
    widgets = [root]

    while widgets:

        widget = widgets.pop()

        try:
            widgets.extend(widget.winfo_children())
        except (AttributeError, TypeError, TclError):
            continue

        kind = next(
            (
                cls.__name__
                for cls in type(widget).__mro__
                if cls.__name__ in ACCENT_FIELDS
            ),
            None
        )

        if kind is None:
            continue

        for field, palette_key in ACCENT_FIELDS[kind].items():

            old = previous.get(kind, {}).get(field)
            new = updated.get(kind, {}).get(field)

            if old is None or new is None:
                continue

            known = [normalize_color(old)]

            known.extend(
                normalize_color(palette[palette_key])
                for palette in PALETTES.values()
            )

            try:
                current = normalize_color(widget.cget(field))

                if current in known and current != normalize_color(new):

                    widget.configure(**{field: new})
                    count += 1

            except (AttributeError, ValueError, TypeError, TclError):
                continue

    return count


def apply_team_theme(team, root=None):

    team_label(team)

    theme = THEME_DIRECTORY / f"{team}.json"

    if not theme.is_file():
        raise FileNotFoundError("Team theme file unavailable")

    previous = deepcopy(ctk.ThemeManager.theme)

    ctk.set_default_color_theme(str(theme))

    if root is not None:
        repaint_default_accents(
            root,
            previous,
            ctk.ThemeManager.theme
        )

    return team_label(team)
