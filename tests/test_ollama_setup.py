import unittest

from gui.ollama_setup import build_setup_text


class TestOllamaSetup(unittest.TestCase):

    def test_current_configuration(self):
        text = build_setup_text({
            "ai": {
                "endpoint": "http://127.0.0.1:11434",
                "model": "qwen2.5:3b"
            }
        })

        self.assertIn("Server: http://127.0.0.1:11434", text)
        self.assertIn("Model: qwen2.5:3b", text)

    def test_missing_configuration(self):
        self.assertIn("Server: Unavailable", build_setup_text())

    def test_connection_not_claimed(self):
        self.assertIn(
            "Connection status: Not tested",
            build_setup_text()
        )

    def test_local_connection_instructions(self):
        self.assertIn(
            "http://127.0.0.1:11434",
            build_setup_text()
        )

    def test_windows_host_instructions(self):
        self.assertIn("OLLAMA_HOST", build_setup_text())

    def test_network_boundary(self):
        self.assertIn(
            "Do not expose the Ollama API to the public internet",
            build_setup_text()
        )


if __name__ == "__main__":
    unittest.main()
