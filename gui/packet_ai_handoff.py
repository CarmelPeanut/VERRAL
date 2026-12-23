"""Send selected packet observations to the existing AI workspace."""

from agent.packet_interpretation import build_packet_interpretation
from gui.operation_guard import protected_flags


def open_packet_interpretation(window, result, selection):
    if any(protected_flags(window)):
        return False

    question = build_packet_interpretation(result, selection)

    window.show_page("AI Chat")
    window.change_mode("Tutor")

    if (
        window.current_page != "AI Chat"
        or window.agent_mode != "Tutor"
    ):
        return False

    window.mode_selector.set("Tutor")

    window.chat_entry.delete(0, "end")
    window.chat_entry.insert(0, question)
    window.chat_entry.focus_set()

    return True
