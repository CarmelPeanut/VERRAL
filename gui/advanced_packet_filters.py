"""Compact structured packet filtering dialog."""

import customtkinter as ctk

from tools.packet_filters import build_filter, PacketFilter


def open_advanced_filters(parent, current, callback):
    window = ctk.CTkToplevel(parent)

    window.title("VERRAL — Advanced Packet Filters")
    window.geometry("480x470")
    window.transient(parent.winfo_toplevel())
    window.grab_set()

    window.grid_columnconfigure(1, weight=1)

    entries = {}

    definitions = (
        ("Source IP, CIDR or MAC", "source"),
        ("Destination IP, CIDR or MAC", "destination"),
        ("TCP/UDP port", "port"),
        ("Minimum packet bytes", "min_length"),
        ("Maximum packet bytes", "max_length"),
        ("From time (seconds)", "start_time"),
        ("To time (seconds)", "end_time")
    )

    for row, (label, key) in enumerate(definitions):
        ctk.CTkLabel(
            window, text=label
        ).grid(
            row=row, column=0,
            sticky="w", padx=14, pady=8
        )

        entry = ctk.CTkEntry(window)
        entry.grid(
            row=row, column=1,
            sticky="ew", padx=14, pady=8
        )

        value = getattr(current, key)

        if value is not None:
            entry.insert(0, str(value))

        entries[key] = entry

    status = ctk.CTkLabel(
        window,
        text="Leave unused filters blank.",
        wraplength=430
    )
    status.grid(row=7, column=0, columnspan=2, pady=10)

    def apply():
        try:
            criteria = build_filter(**{
                key: entry.get()
                for key, entry in entries.items()
            })
        except ValueError as error:
            status.configure(text=str(error), text_color="#ef4444")
            return

        callback(criteria)
        window.destroy()

    def clear():
        callback(PacketFilter())
        window.destroy()

    buttons = ctk.CTkFrame(window, fg_color="transparent")
    buttons.grid(
        row=8, column=0, columnspan=2,
        padx=14, pady=8, sticky="ew"
    )

    ctk.CTkButton(
        buttons, text="Clear Advanced",
        command=clear
    ).pack(side="left")

    ctk.CTkButton(
        buttons, text="Apply Filters",
        command=apply
    ).pack(side="right")

    return window
