"""Central guided practice workspace."""

import customtkinter as ctk

from gui.guided_panel import GuidancePanel
from gui.ollama_setup import open_ollama_setup
from gui.learning_session import get_learning_session


TOPICS = {
    "red": "Red Team",
    "blue": "Blue Team",
    "purple": "Purple Team",
    "review": "Evidence and Reporting"
}


def mount_learning_entry(window):
    session = get_learning_session(window)

    frame = ctk.CTkFrame(window.content)
    frame.pack(fill="x", padx=25, pady=(0, 10))

    button = ctk.CTkButton(
        frame,
        text="Guided Investigation",
        command=lambda: window.show_page(
            "Guided Investigation"
        )
    )

    button.pack(side="left", padx=12, pady=10)

    ctk.CTkButton(
        frame,
        text="Ollama Setup",
        command=lambda: open_ollama_setup(window)
    ).pack(side="left", padx=8, pady=10)


    def update_guidance():
        session.enabled = switch.get() == 1

        if not session.enabled:
            session.requested_topic = None

        button.configure(
            state="normal" if session.enabled else "disabled"
        )

    switch = ctk.CTkSwitch(
        frame,
        text="Learning guides",
        command=update_guidance
    )

    switch.pack(side="right", padx=12)

    if session.enabled:
        switch.select()
    else:
        switch.deselect()

    update_guidance()


class LearningWorkspace(ctk.CTkFrame):

    def __init__(self, window):
        super().__init__(window.content)

        self.window = window
        self.session = get_learning_session(window)
        self.panel = None

        ctk.CTkLabel(
            self,
            text="Learn using synthetic investigation evidence.",
            font=("Arial", 15)
        ).pack(anchor="w", padx=15, pady=10)

        self.progress = ctk.CTkLabel(self, text="")
        self.progress.pack(anchor="w", padx=15)

        controls = ctk.CTkFrame(self)
        controls.pack(fill="x", padx=12, pady=10)

        self.selector = ctk.CTkOptionMenu(
            controls,
            values=list(TOPICS.values()),
            command=self.select_topic
        )

        self.selector.pack(side="left", padx=8, pady=8)

        ctk.CTkButton(
            controls,
            text="Next Lesson",
            command=self.next_lesson
        ).pack(side="left", padx=8)

        ctk.CTkButton(
            controls,
            text="Open Workspace",
            command=self.open_workspace
        ).pack(side="left", padx=8)

        self.show_topic()

    def refresh_progress(self):
        completed, total = self.session.progress()

        self.progress.configure(
            text=f"Lessons completed: {completed} / {total}"
        )

    def show_topic(self):
        if self.panel is not None:
            self.panel.destroy()

        topic = self.session.topic

        self.selector.set(TOPICS[topic])

        self.panel = GuidancePanel(
            self,
            topic,
            on_correct=lambda: self.complete(topic)
        )

        self.panel.pack(fill="x", padx=12, pady=8)
        self.panel.toggle()

        self.refresh_progress()

    def complete(self, topic):
        self.session.mark_complete(topic)
        self.refresh_progress()

    def select_topic(self, label):
        topic = next(
            key for key, value in TOPICS.items()
            if value == label
        )

        self.session.choose(topic)
        self.show_topic()

    def next_lesson(self):
        self.session.next_topic()
        self.show_topic()

    def open_workspace(self):
        self.window.show_page(
            self.session.request_workspace()
        )


def mount_learning_workspace(window):
    page = LearningWorkspace(window)
    page.pack(fill="both", expand=True, padx=15, pady=10)
