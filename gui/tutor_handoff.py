"""Transfer educational questions to AI Tutor."""

from tkinter import messagebox

from gui.guided_content import get_lesson
from gui.guided_practice import get_exercise
from gui.operation_guard import protected_flags


def build_tutor_question(topic):
    lesson = get_lesson(topic)
    exercise = get_exercise(topic)

    return (
        f"Help me understand {lesson.title}. "
        f"Here is a synthetic example: {exercise.evidence}. "
        "Explain what the evidence establishes, "
        "what it does not establish, and why."
    )


def open_tutor_for_topic(window, topic):
    if any(protected_flags(window)):
        messagebox.showinfo(
            "Application Busy",
            "Wait for the current operation to finish."
        )
        return False

    question = build_tutor_question(topic)

    window.show_page("AI Chat")
    window.change_mode("Tutor")

    if window.agent_mode != "Tutor":
        return False

    window.mode_selector.set("Tutor")

    window.chat_entry.delete(0, "end")
    window.chat_entry.insert(0, question)
    window.chat_entry.focus_set()

    return True
