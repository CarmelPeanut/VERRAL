import os
import unittest
import requests

from unittest.mock import MagicMock, patch
from agent.ai_provider import create_provider
from config.settings_manager import get_default_settings


class TestAITransportPolicy(unittest.TestCase):

    def setUp(self):
        self.response = MagicMock()
        self.response.status_code = 307
        self.response.__enter__.return_value = self.response

        self.post = MagicMock(return_value=self.response)
        self.get = MagicMock(return_value=self.response)

        self.provider = create_provider(
            get_default_settings(),
            post=self.post,
            get=self.get
        )

        self.messages = [
            {"role": "user", "content": "Synthetic question"}
        ]

    def verify_request(self, request):
        request.assert_called_once()
        options = request.call_args.kwargs

        self.assertFalse(options["allow_redirects"])
        self.assertEqual(options["proxies"], {"no_proxy": "*"})
        self.response.json.assert_not_called()

    def test_completion_redirect_rejected(self):
        with self.assertRaisesRegex(ValueError, "redirects"):
            self.provider.complete(self.messages)

        self.verify_request(self.post)

    def test_stream_redirect_rejected(self):
        with self.assertRaisesRegex(ValueError, "redirects"):
            self.provider.stream(self.messages, lambda text: None)

        self.verify_request(self.post)
        self.response.iter_lines.assert_not_called()

    def test_model_discovery_redirect_rejected(self):
        with self.assertRaisesRegex(ValueError, "redirects"):
            self.provider.list_models()

        self.verify_request(self.get)

    def test_environment_proxy_bypassed(self):
        environment = {
            "HTTP_PROXY": "http://192.0.2.1:8080",
            "HTTPS_PROXY": "http://192.0.2.1:8080",
            "ALL_PROXY": "http://192.0.2.1:8080"
        }

        with patch.dict(os.environ, environment, clear=True):
            with requests.Session() as session:
                for scheme in ("http", "https"):
                    url = f"{scheme}://192.168.56.1:11434"

                    settings = session.merge_environment_settings(
                        url,
                        {"no_proxy": "*"},
                        False,
                        True,
                        None
                    )

                    self.assertIsNone(
                        requests.utils.select_proxy(
                            url, settings["proxies"]
                        )
                    )


if __name__ == "__main__":
    unittest.main()
