import unittest

from threading import Event
from time import monotonic
from types import SimpleNamespace, MethodType
from unittest.mock import Mock

from gui.app import PentesterGUI
from gui.operation_state import Operation, OperationState
from gui.worker_events import WorkerEvents


class TestStreamingGUI(unittest.TestCase):

    def setUp(self):
        self.window = SimpleNamespace(
            agent_mode="Tutor",
            current_page="AI Chat",
            chat_busy=True,
            chat_output="You:\nQuestion\n\n",
            chat_messages=[
                {"role": "system", "content": "System"},
                {"role": "user", "content": "Question"}
            ],
            _chat_stream_text="",
            _chat_cancel_event=Event(),
            _chat_generation_started=monotonic(),
            chat_box=Mock(),
            chat_status_label=Mock(),
            send_button=Mock(),
            clear_button=Mock(),
            stop_button=Mock(),
            save_memory=Mock()
        )

        self.window.chat_box.yview.return_value = (0.8, 1.0)

        for name in (
            "_apply_worker_event",
            "refresh_chat",
            "stop_generation"
        ):
            setattr(
                self.window, name,
                MethodType(
                    getattr(PentesterGUI, name),
                    self.window
                )
            )

    def event(self, name, value=None):
        self.window._apply_worker_event(name, value)

    def test_partial_buffer(self):
        self.event("chat_chunk", "Hello")
        self.event("chat_chunk", " world")

        self.assertEqual(
            self.window._chat_stream_text,
            "Hello world"
        )

        self.window.save_memory.assert_not_called()

    def test_partials_not_added_to_context(self):
        self.event("chat_chunk", "Partial")

        self.assertEqual(len(self.window.chat_messages), 2)

    def test_final_response_saved_once(self):
        self.event("chat_chunk", "Final answer")
        self.event("chat_response", "Final answer")

        self.assertEqual(self.window._chat_stream_text, "")
        self.assertEqual(
            self.window.chat_output.count("Final answer"), 1
        )

        self.window.save_memory.assert_called_once()

    def test_final_response_context(self):
        self.event("chat_response", "Complete")

        self.assertEqual(self.window.chat_messages[-1], {
            "role": "assistant",
            "content": "Complete"
        })

    def test_stop_sets_cancel_event(self):
        self.assertTrue(self.window.stop_generation())

        self.assertTrue(
            self.window._chat_cancel_event.is_set()
        )

        self.assertTrue(self.window.chat_busy)

    def test_repeated_stop_does_not_restart(self):
        self.assertTrue(self.window.stop_generation())
        self.assertFalse(self.window.stop_generation())

    def test_stop_unavailable_in_agent_mode(self):
        self.window.agent_mode = "Agent"

        self.assertFalse(self.window.stop_generation())

    def test_idle_stop_rejected(self):
        self.window.chat_busy = False

        self.assertFalse(self.window.stop_generation())

    def test_cancel_preserves_partial_display(self):
        self.event("chat_cancelled", "Partial answer")

        self.assertIn(
            "Partial answer",
            self.window.chat_output
        )

        self.assertIn(
            "Generation stopped by user",
            self.window.chat_output
        )

        self.window.save_memory.assert_called_once()

    def test_cancel_retains_incomplete_turn(self):
        self.event("chat_cancelled", "Partial")

        messages = self.window.chat_messages

        self.assertEqual(len(messages), 3)
        self.assertEqual(messages[-2]["role"], "user")
        self.assertEqual(messages[-2]["status"], "interrupted")
        self.assertEqual(messages[-1]["status"], "interrupted")
        self.assertEqual(messages[-1]["content"], "Partial")

    def test_error_preserves_partial_display(self):
        self.event("chat_chunk", "Partial")
        self.event("chat_error", "Connection interrupted")

        self.assertIn("Partial", self.window.chat_output)
        self.assertIn("Connection interrupted", self.window.chat_output)

        self.window.save_memory.assert_not_called()

    def test_terminal_clears_generation_state(self):
        self.event("chat_finished")

        self.assertFalse(self.window.chat_busy)
        self.assertIsNone(self.window._chat_cancel_event)
        self.assertIsNone(self.window._chat_generation_started)

    def test_incremental_rendering(self):
        self.window.refresh_chat()

        box = self.window.chat_box
        box.delete.reset_mock()
        box.insert.reset_mock()

        self.event("chat_chunk", "First")
        self.window.refresh_chat()

        box.insert.assert_called_with("end", "Tutor:\nFirst")

        self.event("chat_chunk", " second")
        self.window.refresh_chat()

        box.insert.assert_called_with("end", " second")
        box.delete.assert_not_called()

    def test_scrollback_preserved(self):
        self.window.refresh_chat()

        box = self.window.chat_box
        box.yview.return_value = (0.1, 0.5)
        box.see.reset_mock()

        self.event("chat_chunk", "New text")
        self.window.refresh_chat()

        box.see.assert_not_called()

    def test_waiting_status_and_timer(self):
        self.window.refresh_chat()

        status = self.window.chat_status_label.configure.call_args
        self.assertIn("Waiting for model", status.kwargs["text"])
        self.assertIn("s", status.kwargs["text"])

    def test_stop_button_enabled_during_generation(self):
        self.window.refresh_chat()

        self.window.stop_button.configure.assert_called_with(
            state="normal"
        )

    def test_stop_button_disabled_after_stop(self):
        self.window.stop_generation()

        self.window.stop_button.configure.assert_called_with(
            state="disabled"
        )


class TestStreamingEventIsolation(unittest.TestCase):

    def test_chunk_is_nonterminal(self):
        state = OperationState()
        events = WorkerEvents(state)
        token = state.begin(Operation.CHATTING)

        self.assertTrue(
            events.publish(token, "chat_chunk", "Hello")
        )

        item = events.get_nowait()

        self.assertTrue(events.accepts(item))
        self.assertFalse(events.complete(item))

    def test_selection_rejects_streaming_events(self):
        state = OperationState()
        events = WorkerEvents(state)
        token = state.begin(Operation.SELECTING)

        for name in ("chat_chunk", "chat_cancelled"):
            self.assertFalse(
                events.publish(token, name, "Test")
            )

    def test_invalid_stream_payload_rejected(self):
        state = OperationState()
        events = WorkerEvents(state)
        token = state.begin(Operation.CHATTING)

        self.assertFalse(
            events.publish(token, "chat_chunk", 123)
        )


if __name__ == "__main__":
    unittest.main()
