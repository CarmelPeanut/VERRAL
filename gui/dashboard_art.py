"""Optional VERRAL Dashboard artwork."""

import tkinter as tk

from math import ceil
from pathlib import Path

IMAGE_PATH = (
    Path(__file__).resolve().parent
    / "assets"
    / "verral_dashboard.png"
)


def mount_dashboard_art(window):
    if not IMAGE_PATH.is_file():
        return None

    if not isinstance(window, tk.Misc):
        return None

    try:
        original = tk.PhotoImage(
            master=window,
            file=str(IMAGE_PATH)
        )

        width = original.width()
        height = original.height()

        crop_height = min(height, width // 5)
        top = max(0, (height - crop_height) // 2 - 20)

        window.update_idletasks()

        available_width = window.content.winfo_width()
        available_height = window.winfo_height()

        if available_width <= 1:
            available_width = 780

        if available_height <= 1:
            available_height = 700

        target_width = max(
            240, min(740, available_width - 30)
        )

        target_height = (
            190 if available_height >= 660 else 140
        )

        factor = max(
            1,
            ceil(width / target_width),
            ceil(crop_height / target_height)
        )

        display = tk.PhotoImage(master=window)

        display.tk.call(
            str(display), "copy", str(original),
            "-from", 0, top, width, top + crop_height,
            "-subsample", factor, factor
        )

        label = tk.Label(
            window.content,
            image=display,
            borderwidth=0,
            highlightthickness=0
        )

        label.image = display

        label.pack(anchor="center", padx=15, pady=(0, 8))

        return label

    except (tk.TclError, OSError) as error:
        print(f"Dashboard artwork unavailable: {error}")
        return None
