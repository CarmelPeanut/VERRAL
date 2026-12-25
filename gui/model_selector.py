"""Non-blocking installed-model selection for AI settings."""

import customtkinter as ctk

from queue import Queue, Empty
from threading import Thread

from config.settings_actions import check_ollama_connection


class EditableModelField(ctk.CTkComboBox):

    def delete(self, first, last=None):
        self.set("")

    def insert(self, index, value):
        self.set(str(value))


class ModelSelector(ctk.CTkFrame):

    def __init__(
        self, master, value,
        settings_provider, state_provider,
        state="normal"
    ):
        super().__init__(master, fg_color="transparent")

        self.settings_provider = settings_provider
        self.state_provider = state_provider

        self.pending = False
        self.poll_id = None

        self.combo = EditableModelField(
            self,
            values=[value],
            state=state
        )

        self.combo.set(value)

        self.combo.pack(
            side="left", fill="x", expand=True,
            padx=(0, 10)
        )

        self.refresh_button = ctk.CTkButton(
            self,
            text="Refresh Models",
            width=130,
            command=self.refresh,
            state=state
        )

        self.refresh_button.pack(side="left")

        self.status = ctk.CTkLabel(
            self,
            text="",
            text_color="gray"
        )

        self.status.pack(side="bottom", anchor="w")

    def refresh(self):
        if self.pending:
            return False

        if not callable(self.state_provider):
            return False

        if any(self.state_provider()):
            return False

        if self.combo.cget("state") == "disabled":
            return False

        settings = self.settings_provider()

        self.pending = True
        self.results = Queue(maxsize=1)

        self.refresh_button.configure(state="disabled")

        self.status.configure(
            text="Discovering installed models..."
        )

        def worker():
            try:
                result = check_ollama_connection(
                    settings,
                    authorized=True,
                    include_models=True
                )
                self.results.put((True, result["models"]))

            except Exception:
                self.results.put((False, []))

        Thread(target=worker, daemon=True).start()

        self.poll_id = self.after(50, self.poll_results)

        return True

    def poll_results(self):
        self.poll_id = None

        try:
            success, names = self.results.get_nowait()

        except Empty:
            self.poll_id = self.after(50, self.poll_results)
            return

        self.pending = False

        self.refresh_button.configure(state="normal")

        if not success:
            self.status.configure(
                text="Unable to reach Ollama. Check connection."
            )
            return

        current = self.combo.get()

        values = list(dict.fromkeys(
            [name for name in [current, *names] if name]
        ))

        self.combo.configure(values=values)

        self.combo.set(current)

        self.status.configure(
            text=f"{len(names)} available model(s). Select and save."
        )

    def destroy(self):
        if self.poll_id is not None:
            self.after_cancel(self.poll_id)
            self.poll_id = None

        super().destroy()
