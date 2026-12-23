"""Blue Team interactive packet evidence workspace."""

import json
from pathlib import Path
from tkinter import filedialog, ttk

import customtkinter as ctk
from gui.packet_ai_handoff import open_packet_interpretation

from tools.packet_evidence_export import export_packet_selection
from gui.operation_guard import protected_flags
from gui.evidence_handoff import transfer_explorer_capture

from gui.advanced_packet_filters import open_advanced_filters
from tools.packet_filters import PacketFilter, apply_packet_filter
from gui.packet_statistics_window import open_statistics_window

from tools.packet_explorer import (
    available_protocols,
    filter_packets
)


class PacketExplorerPage(ctk.CTkFrame):

    PAGE_SIZE = 100

    def __init__(self, master, launch_callback, selection_callback=None):
        super().__init__(master)

        self.launch_callback = launch_callback
        self.selection_callback = selection_callback
        self.capture_path = None
        self.result = None
        self.filtered = []
        self.advanced_filter = PacketFilter()
        self.visible_packets = {}
        self.page_index = 0
        self.busy = False

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(4, weight=3)
        self.grid_rowconfigure(6, weight=2)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=12, pady=10)

        ctk.CTkLabel(
            header, text="Packet Explorer",
            font=ctk.CTkFont(size=22, weight="bold")
        ).pack(side="left")

        self.select_button = ctk.CTkButton(
            header, text="Open Capture",
            command=self.choose_capture, width=120
        )
        self.select_button.pack(side="right")

        ctk.CTkButton(
            header,
            text="Use in Correlation",
            width=140,
            command=lambda: transfer_explorer_capture(
                self.winfo_toplevel(),
                busy=any(protected_flags(self.winfo_toplevel()))
            )
        ).pack(side="right", padx=8)


        ctk.CTkButton(
            header,
            text="Ask AI",
            width=85,
            command=self.ask_ai
        ).pack(side="right", padx=8)

        self.filename = ctk.CTkLabel(
            self, text="No capture selected"
        )
        self.filename.grid(row=1, column=0, sticky="w", padx=15)

        controls = ctk.CTkFrame(self, fg_color="transparent")
        controls.grid(row=2, column=0, sticky="ew", padx=12, pady=8)

        self.permission = ctk.CTkCheckBox(
            controls, text="Authorized to inspect this capture"
        )
        self.permission.pack(side="left", padx=5)

        self.run_button = ctk.CTkButton(
            controls, text="Explore Packets",
            command=self.submit, width=140
        )
        self.run_button.pack(side="right")

        filters = ctk.CTkFrame(self)
        filters.grid(row=3, column=0, sticky="ew", padx=12, pady=5)

        self.protocol = ctk.CTkOptionMenu(
            filters, values=["All"],
            command=lambda value: self.apply_filter(),
            width=105
        )
        self.protocol.pack(side="left", padx=8, pady=8)

        self.search = ctk.CTkEntry(
            filters, placeholder_text="Search address, port, protocol..."
        )
        self.search.pack(side="left", fill="x", expand=True, padx=5)
        self.search.bind("<Return>", lambda event: self.apply_filter())

        ctk.CTkButton(
            filters, text="Filter", width=65,
            command=self.apply_filter
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            filters, text="Clear", width=65,
            command=self.clear_filter
        ).pack(side="left", padx=(0, 8))

        self.advanced_button = ctk.CTkButton(
            filters,
            text="Advanced",
            width=85,
            command=self.show_advanced_filters
        )
        self.advanced_button.pack(side="left", padx=(0, 8))

        table = ctk.CTkFrame(self)
        table.grid(row=4, column=0, sticky="nsew", padx=12, pady=5)
        table.grid_columnconfigure(0, weight=1)
        table.grid_rowconfigure(0, weight=1)

        dark = ctk.get_appearance_mode() == "Dark"
        background = "#18202b" if dark else "#ffffff"
        foreground = "#e5e7eb" if dark else "#172033"

        style = ttk.Style(self)
        style.configure(
            "VerralExplorer.Treeview",
            background=background,
            fieldbackground=background,
            foreground=foreground,
            rowheight=25
        )

        style.map(
            "VerralExplorer.Treeview",
            background=[("selected", "#2563eb")],
            foreground=[("selected", "#ffffff")]
        )

        columns = (
            "number", "time", "protocol",
            "source", "destination", "ports", "length"
        )

        self.tree = ttk.Treeview(
            table,
            columns=columns,
            show="headings",
            selectmode="browse",
            style="VerralExplorer.Treeview"
        )

        for column, title, width in (
            ("number", "No.", 55),
            ("time", "Time (s)", 85),
            ("protocol", "Protocol", 95),
            ("source", "Source", 140),
            ("destination", "Destination", 140),
            ("ports", "Ports", 100),
            ("length", "Bytes", 65)
        ):
            self.tree.heading(column, text=title)
            self.tree.column(column, width=width, minwidth=50)

        self.tree.grid(row=0, column=0, sticky="nsew")

        scrollbar = ttk.Scrollbar(
            table, orient="vertical", command=self.tree.yview
        )
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.bind("<<TreeviewSelect>>", self.show_packet)

        paging = ctk.CTkFrame(self, fg_color="transparent")
        paging.grid(row=5, column=0, sticky="ew", padx=12, pady=5)

        self.previous = ctk.CTkButton(
            paging, text="Previous", width=85,
            command=lambda: self.move_page(-1)
        )
        self.previous.pack(side="left")

        self.count_label = ctk.CTkLabel(paging, text="No packets")
        self.count_label.pack(side="left", padx=12)

        self.next_button = ctk.CTkButton(
            paging, text="Next", width=85,
            command=lambda: self.move_page(1)
        )
        self.next_button.pack(side="right")

        ctk.CTkButton(
            paging,
            text="Statistics",
            width=95,
            command=self.show_statistics
        ).pack(side="right", padx=8)

        ctk.CTkButton(
            paging,
            text="Export Selection",
            width=125,
            command=self.export_selection
        ).pack(side="right", padx=8)

        self.details = ctk.CTkTextbox(self, wrap="word", height=130)
        self.details.grid(
            row=6, column=0, sticky="nsew", padx=12, pady=5
        )
        self.write_details("Select a packet to inspect its details.")

        self.status = ctk.CTkLabel(
            self, text="Ready — offline investigation"
        )
        self.status.grid(row=7, column=0, sticky="w", padx=12, pady=5)

    def write_details(self, text):
        self.details.configure(state="normal")
        self.details.delete("1.0", "end")
        self.details.insert("1.0", text)
        self.details.configure(state="disabled")

    def choose_capture(self):
        if self.busy:
            return

        filename = filedialog.askopenfilename(
            parent=self.winfo_toplevel(),
            title="Open authorized packet evidence",
            filetypes=[("Packet captures", "*.pcap *.pcapng")]
        )

        if filename:
            self.set_capture(filename)

    def set_capture(self, filename, *, notify=True):
        if self.busy:
            return False

        self.capture_path = filename
        self.filename.configure(text=Path(filename).name)
        self.permission.deselect()
        self.result = None
        self.clear_filter()

        if notify and callable(self.selection_callback):
            self.selection_callback(filename)

        self.status.configure(
            text="Ready — offline investigation",
            text_color="gray"
        )

        return True

    def submit(self):
        if self.busy:
            return

        if not self.capture_path:
            self.show_error("Select a capture first.")
            return

        if self.permission.get() != 1:
            self.show_error("Capture authorization is required.")
            return

        try:
            result = self.launch_callback(
                self.capture_path, authorized=True
            )

            if result is False:
                self.show_error("Explorer could not start.")
                return

        except Exception as error:
            self.show_error(f"Could not start: {type(error).__name__}")
            return

        self.permission.deselect()
        self.set_busy(True)

    def set_busy(self, busy):
        self.busy = bool(busy)
        state = "disabled" if self.busy else "normal"

        for widget in (
            self.select_button, self.run_button, self.permission
        ):
            widget.configure(state=state)

        if self.busy:
            self.status.configure(
                text="Reading packet evidence...",
                text_color="#eab308"
            )

    def show_error(self, message):
        self.set_busy(False)
        self.status.configure(text=message, text_color="#ef4444")

    def show_result(self, result):
        self.set_busy(False)
        if self.result is not result:
            self.result = result

            self.filename.configure(text=result["capture_name"])

            self.protocol.configure(
                values=["All"] + available_protocols(result["packets"])
            )

            self.clear_filter()

        message = f'{result["packet_count"]} packets loaded'

        if result["truncated"]:
            message += " — analysis limit reached"

        self.status.configure(text=message, text_color="#22c55e")

    def show_advanced_filters(self):
        open_advanced_filters(
            self, self.advanced_filter,
            self.set_advanced_filter
        )

    def set_advanced_filter(self, criteria):
        self.advanced_filter = criteria
        self.apply_filter()

    def clear_filter(self):
        self.advanced_filter = PacketFilter()
        self.protocol.set("All")
        self.search.delete(0, "end")
        self.apply_filter()

    def apply_filter(self):
        packets = self.result["packets"] if self.result else []

        self.filtered = filter_packets(
            packets,
            protocol=self.protocol.get(),
            query=self.search.get()
        )

        self.filtered = apply_packet_filter(
            self.filtered, self.advanced_filter
        )

        self.advanced_button.configure(
            text="Advanced ●"
            if self.advanced_filter.active else "Advanced"
        )

        self.page_index = 0
        self.render_packets()

    def move_page(self, offset):
        last = max(0, (len(self.filtered) - 1) // self.PAGE_SIZE)
        self.page_index = max(0, min(last, self.page_index + offset))
        self.render_packets()

    def render_packets(self):
        self.tree.delete(*self.tree.get_children())
        self.visible_packets = {}

        start = self.page_index * self.PAGE_SIZE
        stop = min(start + self.PAGE_SIZE, len(self.filtered))

        for packet in self.filtered[start:stop]:
            identifier = str(packet["number"])
            self.visible_packets[identifier] = packet

            protocol = (
                packet["protocols"][-1].upper()
                if packet["protocols"] else "UNKNOWN"
            )

            source_port = packet["tcp_source_port"]
            destination_port = packet["tcp_destination_port"]

            if source_port is None:
                source_port = packet["udp_source_port"]
                destination_port = packet["udp_destination_port"]

            ports = (
                f"{source_port} → {destination_port}"
                if source_port is not None else "-"
            )

            self.tree.insert(
                "", "end", iid=identifier,
                values=(
                    packet["number"],
                    f'{packet["time"]:.6f}',
                    protocol,
                    packet["source"] or packet["mac_source"] or "-",
                    packet["destination"] or packet["mac_destination"] or "-",
                    ports,
                    packet["length"]
                )
            )

        self.count_label.configure(
            text=(
                f"{start + 1 if stop else 0}–{stop} "
                f"of {len(self.filtered)} packets"
            )
        )

        self.previous.configure(
            state="normal" if start else "disabled"
        )

        self.next_button.configure(
            state="normal" if stop < len(self.filtered) else "disabled"
        )

        self.write_details("Select a packet to inspect its details.")

    def ask_ai(self):
        if self.result is None or not self.filtered:
            self.status.configure(
                text="Select packet evidence for interpretation.",
                text_color="#eab308"
            )
            return

        if self.busy or any(protected_flags(self.winfo_toplevel())):
            self.status.configure(
                text="Another application operation is active.",
                text_color="#eab308"
            )
            return

        open_packet_interpretation(
            self.winfo_toplevel(),
            self.result,
            self.filtered
        )

    def export_selection(self):
        if self.busy or any(protected_flags(self.winfo_toplevel())):
            self.status.configure(
                text="Another operation is active.",
                text_color="#eab308"
            )
            return

        if self.result is None or not self.filtered:
            self.status.configure(
                text="No packet evidence selected for export.",
                text_color="#eab308"
            )
            return

        try:
            exported = export_packet_selection(
                self.result,
                self.filtered,
                authorized=True
            )
        except (OSError, ValueError, RuntimeError, TypeError) as error:
            self.status.configure(
                text=f"Export failed: {error}",
                text_color="#ef4444"
            )
            return

        filename = Path(exported["report_path"]).name

        if exported["completion_audited"]:
            self.status.configure(
                text=f"Saved reports/{filename}",
                text_color="#22c55e"
            )
        else:
            self.status.configure(
                text="Report saved — completion audit failed.",
                text_color="#eab308"
            )

    def show_statistics(self):
        if self.result is None:
            self.status.configure(
                text="Load packet evidence first.",
                text_color="#eab308"
            )
            return

        open_statistics_window(
            self,
            self.filtered,
            self.result["packet_count"],
            self.result["truncated"]
        )

    def show_packet(self, event=None):
        selected = self.tree.selection()

        if selected:
            packet = self.visible_packets.get(selected[0])

            if packet is not None:
                self.write_details(json.dumps(packet, indent=2))
