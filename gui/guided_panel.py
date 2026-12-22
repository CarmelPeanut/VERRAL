"""Optional contextual learning panel."""

import tkinter as tk

import customtkinter as ctk

from gui.guided_content import get_lesson, get_workflow
from gui.tutor_handoff import open_tutor_for_topic
from gui.guided_practice import (
    get_exercise,
    evaluate_answer
)


class GuidancePanel(ctk.CTkFrame):

    def __init__(self, master, topic, on_correct=None):
        super().__init__(master)

        self.topic = topic
        self.on_correct = on_correct
        self.lesson = get_lesson(topic)
        self.exercise = get_exercise(topic)
        self.expanded = False

        self.toggle_button = ctk.CTkButton(
            self,
            text="Show Learning Guide",
            command=self.toggle
        )

        self.toggle_button.pack(
            anchor="w", padx=12, pady=8
        )

        self.body = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            height=260
        )

        self.labels = []

        self.add_text(
            self.lesson.title,
            font=("Arial", 17, "bold")
        )

        self.add_text(self.lesson.objective)
        self.add_text(self.lesson.explanation)
        self.add_text(self.lesson.takeaway)

        self.add_text(
            "Using this workspace",
            font=("Arial", 15, "bold")
        )

        self.add_text(get_workflow(topic))

        ctk.CTkButton(
            self.body,
            text="Ask Tutor",
            command=lambda: open_tutor_for_topic(
                self.winfo_toplevel(),
                self.topic
            )
        ).pack(anchor="w", padx=12, pady=10)



        self.add_text(
            "Practice - synthetic evidence",
            font=("Arial", 15, "bold")
        )

        self.add_text(self.exercise.evidence)
        self.add_text(self.exercise.question)

        self.answer = tk.IntVar(master=self, value=-1)

        for index, choice in enumerate(self.exercise.choices):
            button = ctk.CTkRadioButton(
                self.body,
                text=choice,
                variable=self.answer,
                value=index
            )

            button.pack(
                anchor="w", padx=12, pady=5
            )

        ctk.CTkButton(
            self.body,
            text="Check Answer",
            command=self.check_answer
        ).pack(anchor="w", padx=12, pady=10)

        self.feedback = self.add_text("")

    def add_text(self, text, **kwargs):
        label = ctk.CTkLabel(
            self.body,
            text=text,
            wraplength=650,
            justify="left",
            anchor="w",
            **kwargs
        )

        label.pack(
            fill="x", padx=12, pady=5
        )

        self.labels.append(label)
        return label

    def toggle(self):
        self.expanded = not self.expanded

        if self.expanded:
            self.body.pack(
                fill="x", padx=8, pady=(0, 8)
            )

            self.toggle_button.configure(
                text="Hide Learning Guide"
            )

        else:
            self.body.pack_forget()

            self.toggle_button.configure(
                text="Show Learning Guide"
            )

    def check_answer(self):
        if self.answer.get() == -1:
            self.feedback.configure(
                text="Select an answer first."
            )
            return

        correct, explanation = evaluate_answer(
            self.topic,
            self.answer.get()
        )

        if correct and self.on_correct is not None:
            self.on_correct()

        prefix = "Correct. " if correct else "Not quite. "

        self.feedback.configure(
            text=prefix + explanation
        )


def mount_guidance(master, topic):
    from gui.learning_session import get_learning_session

    session = get_learning_session(master.winfo_toplevel())

    if not session.enabled:
        return None

    panel = GuidancePanel(
        master,
        topic,
        on_correct=lambda: session.mark_complete(topic)
    )

    panel.pack(fill="x", padx=12, pady=(0, 8))

    if session.consume_request(topic):
        panel.toggle()

    return panel
