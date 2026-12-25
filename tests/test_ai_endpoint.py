import unittest

from config.ai_endpoint import require_local_ai_endpoint


class TestAIEndpoint(unittest.TestCase):

    def test_local_and_private_endpoints(self):
        for endpoint in (
            "http://localhost:11434",
            "http://127.0.0.1:11434",
            "http://192.168.56.1:11434",
            "http://10.0.0.10:11434",
            "http://172.16.0.20:11434",
            "http://[::1]:11434",
            "http://[fd00::10]:11434",
            "https://192.168.1.10:11434"
        ):
            with self.subTest(endpoint=endpoint):
                self.assertEqual(
                    require_local_ai_endpoint(endpoint),
                    endpoint
                )

    def test_public_endpoint_rejected(self):
        with self.assertRaises(ValueError):
            require_local_ai_endpoint("http://192.0.2.10:11434")

    def test_unspecified_address_rejected(self):
        with self.assertRaises(ValueError):
            require_local_ai_endpoint("http://0.0.0.0:11434")

    def test_public_hostname_rejected(self):
        with self.assertRaises(ValueError):
            require_local_ai_endpoint("https://example.com")

    def test_credentials_rejected(self):
        with self.assertRaises(ValueError):
            require_local_ai_endpoint(
                "http://user:password@127.0.0.1:11434"
            )

    def test_invalid_port_rejected(self):
        with self.assertRaises(ValueError):
            require_local_ai_endpoint(
                "http://127.0.0.1:99999"
            )

    def test_api_path_rejected(self):
        with self.assertRaises(ValueError):
            require_local_ai_endpoint(
                "http://127.0.0.1:11434/api/chat"
            )

    def test_query_rejected(self):
        with self.assertRaises(ValueError):
            require_local_ai_endpoint(
                "http://127.0.0.1:11434?test=1"
            )

    def test_invalid_protocol(self):
        with self.assertRaises(ValueError):
            require_local_ai_endpoint(
                "ftp://127.0.0.1:11434"
            )

    def test_whitespace_rejected(self):
        with self.assertRaises(ValueError):
            require_local_ai_endpoint(
                " http://127.0.0.1:11434"
            )


if __name__ == "__main__":
    unittest.main()
