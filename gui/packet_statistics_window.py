"""Statistics viewer for loaded packet evidence."""

import customtkinter as ctk

from tools.packet_explorer_stats import summarize_packets


def open_statistics_window(parent, packets, total, truncated):
    previous = getattr(parent, "_statistics_window", None)

    if previous is not None and previous.winfo_exists():
        previous.destroy()

    summary = summarize_packets(packets)

    window = ctk.CTkToplevel(parent)
    parent._statistics_window = window

    window.title("VERRAL — Packet Statistics")
    window.geometry("760x520")
    window.transient(parent.winfo_toplevel())

    count = summary["packet_count"]

    ctk.CTkLabel(
        window,
        text="Packet Investigation Statistics",
        font=ctk.CTkFont(size=22, weight="bold")
    ).pack(anchor="w", padx=20, pady=(16, 5))

    scope = (
        f"Selected packets: {count:,} of {total:,} | "
        f"Frame bytes: {summary['total_bytes']:,}"
    )

    if truncated:
        scope += " | Capture analysis limited"

    ctk.CTkLabel(
        window, text=scope,
        wraplength=700
    ).pack(anchor="w", padx=20, pady=5)

    tabs = ctk.CTkTabview(window)
    tabs.pack(fill="both", expand=True, padx=15, pady=15)

    def add_view(name, lines):
        panel = tabs.add(name)

        box = ctk.CTkTextbox(
            panel, wrap="none",
            font=("Courier", 13)
        )

        box.pack(fill="both", expand=True, padx=8, pady=8)
        box.insert("1.0", "\n".join(lines))
        box.configure(state="disabled")

    protocols = [
        "PROTOCOL LAYERS",
        "Layers may overlap within the same packet.",
        "",
        f"{'Protocol':<24} {'Packets':>10} {'Share':>10}",
        "-" * 48
    ]

    for name, amount in summary["protocols"].items():
        percent = 100 * amount / count if count else 0

        protocols.append(
            f"{name.upper():<24} {amount:>10,} {percent:>9.1f}%"
        )

    add_view("Protocols", protocols)

    endpoints = [
        "NETWORK ENDPOINTS",
        "",
        f"{'Address':<42} {'Packets':>10}",
        "-" * 55
    ]

    for address, amount in summary["endpoints"].items():
        endpoints.append(f"{address:<42} {amount:>10,}")

    add_view("Endpoints", endpoints)

    conversations = [
        "NETWORK CONVERSATIONS",
        "Bidirectional traffic grouped by endpoints and transport.",
        ""
    ]

    for entry in summary["conversations"]:
        conversations.extend([
            f'{entry["transport"]}: {entry["endpoint_a"]}',
            f'    ↔ {entry["endpoint_b"]}',
            f'    Packets: {entry["packets"]:,}    Bytes: {entry["bytes"]:,}',
            f'    A → B: {entry["a_to_b"]:,}    B → A: {entry["b_to_a"]:,}',
            ""
        ])

    add_view("Conversations", conversations)

    timeline = [
        "PACKET ACTIVITY TIMELINE",
        "Intervals are relative to the capture start.",
        "",
        f"{'Interval (seconds)':<28} {'Packets':>10} {'Bytes':>12}",
        "-" * 54
    ]

    peak = max(
        (entry["packets"] for entry in summary["timeline"]),
        default=1
    )

    for entry in summary["timeline"]:
        interval = f'{entry["start"]:.3f}–{entry["end"]:.3f}'
        bar = "█" * max(1, round(20 * entry["packets"] / peak))

        timeline.extend([
            f'{interval:<28} {entry["packets"]:>10,} {entry["bytes"]:>12,}',
            f"    {bar}"
        ])

    add_view("Timeline", timeline)

    tabs.set("Protocols")
    window.lift()

    return window
