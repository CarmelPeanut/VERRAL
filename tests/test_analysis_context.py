
import unittest
from copy import deepcopy

from dataclasses import replace
from unittest.mock import patch

from config.settings_manager import get_default_settings
from config.assessment_context import create_assessment_context
from agent import pentest_agent as agent


class TestAnalysisContext(unittest.TestCase):

    def setUp(self):

        self.settings = get_default_settings()

        with patch(
            "config.assessment_context.is_authorized",
            return_value=True
        ):

            self.context = create_assessment_context(
                self.settings
            )

        self.findings = [
            {
                "target": "127.0.0.1",
                "port": 8000,
                "protocol": "tcp",
                "state": "open",
                "service": "http"
            }
        ]

        settings_patch = patch(
            "config.settings_manager.load_settings_strict",
            side_effect=lambda: deepcopy(self.settings)
        )
        settings_patch.start()
        self.addCleanup(settings_patch.stop)

        request_patch = patch.object(
            agent.requests,
            "post"
        )

        self.request = request_patch.start()
        self.addCleanup(request_patch.stop)

        self.request.return_value.json.return_value = {
            "message": {
                "content": "Simulated AI assessment"
            }
        }

    def analyze(self):

        return agent.analyze_scan(
            self.findings,
            self.context
        )

    def payload(self):

        return self.request.call_args.kwargs["json"]

    def prompt(self):

        return self.payload()["messages"][1]["content"]

    def test_legacy_compatibility(self):

        result = agent.analyze_scan(self.findings)

        self.assertEqual(
            result,
            "Simulated AI assessment"
        )

    def test_context_accepted(self):

        self.assertEqual(
            self.analyze(),
            "Simulated AI assessment"
        )

    def test_target_attribution(self):

        self.analyze()

        self.assertIn(
            self.context.target,
            self.prompt()
        )

    def test_assessment_id_attribution(self):

        self.analyze()

        self.assertIn(
            self.context.assessment_id,
            self.prompt()
        )

    def test_model_attribution(self):

        self.analyze()

        self.assertEqual(
            self.payload()["model"],
            self.context.model
        )

    def test_custom_model(self):

        context = replace(
            self.context,
            model="test-model"
        )

        agent.analyze_scan(
            self.findings,
            context
        )

        self.assertEqual(
            self.payload()["model"],
            "test-model"
        )

    def test_empty_findings(self):
        result = agent.analyze_scan([], self.context)

        self.assertIn(
            "No open services were detected",
            result
        )

        self.assertIn(
            "AI generation was skipped",
            result
        )

        self.request.assert_not_called()

    def test_targeted_scope_in_prompt(self):
        context = replace(
            self.context,
            assessment_mode="profile_targeted",
            profile_name="Local Test",
            targeted_ports=(8000,)
        )

        agent.analyze_scan(self.findings, context)

        self.assertIn(
            "Targeted TCP ports: 8000",
            self.prompt()
        )

        self.assertNotIn(
            "Nmap default TCP port selection",
            self.prompt()
        )

    def test_outside_targeted_port_rejected(self):
        context = replace(
            self.context,
            assessment_mode="profile_targeted",
            profile_name="Local Test",
            targeted_ports=(8080,)
        )

        with self.assertRaises(ValueError):
            agent.analyze_scan(self.findings, context)

        self.request.assert_not_called()

    def test_empty_targeted_findings(self):
        context = replace(
            self.context,
            assessment_mode="profile_targeted",
            profile_name="Local Test",
            targeted_ports=(8080,)
        )

        result = agent.analyze_scan([], context)

        self.assertIn(
            "Targeted TCP ports: 8080",
            result
        )

        self.request.assert_not_called()

    def test_mismatched_target(self):

        self.findings[0]["target"] = (
            "192.168.56.101"
        )

        with self.assertRaises(ValueError):
            self.analyze()

        self.request.assert_not_called()

    def test_missing_target(self):

        del self.findings[0]["target"]

        with self.assertRaises(ValueError):
            self.analyze()

        self.request.assert_not_called()

    def test_invalid_findings_type(self):

        with self.assertRaises(ValueError):

            agent.analyze_scan(
                {},
                self.context
            )

        self.request.assert_not_called()

    def test_invalid_finding_entry(self):

        with self.assertRaises(ValueError):

            agent.analyze_scan(
                ["invalid"],
                self.context
            )

        self.request.assert_not_called()

    def test_invalid_context_type(self):

        with self.assertRaises(TypeError):

            agent.analyze_scan(
                self.findings,
                {}
            )

        self.request.assert_not_called()

    def test_nonlocal_context(self):

        context = replace(
            self.context,
            target="192.168.57.101"
        )

        with self.assertRaises(PermissionError):

            agent.analyze_scan(
                self.findings,
                context
            )

        self.request.assert_not_called()

    def test_invalid_model(self):

        for model in ["", None, "invalid model"]:

            with self.subTest(model=model):

                context = replace(
                    self.context,
                    model=model
                )

                with self.assertRaises(ValueError):

                    agent.analyze_scan(
                        self.findings,
                        context
                    )

        self.request.assert_not_called()

    def test_invalid_assessment_id(self):

        context = replace(
            self.context,
            assessment_id="invalid"
        )

        with self.assertRaises(ValueError):

            agent.analyze_scan(
                self.findings,
                context
            )

        self.request.assert_not_called()

    def test_generation_limits_preserved(self):

        self.analyze()

        self.assertEqual(
            self.payload()["options"],
            {
                "temperature": 0.1,
                "num_predict": 1024
            }
        )

    def test_custom_generation_settings(self):
        self.settings["ai"]["assessment_token_limit"] = 768
        self.settings["ai"]["assessment_temperature"] = 0.2

        self.analyze()

        self.assertEqual(
            self.payload()["options"],
            {
                "temperature": 0.2,
                "num_predict": 768
            }
        )

    def test_request_timeout_preserved(self):

        self.analyze()

        self.assertEqual(
            self.request.call_args.kwargs["timeout"],
            (10, 300)
        )

    def test_system_prompt_preserved(self):

        self.analyze()

        self.assertEqual(
            self.payload()["messages"][0]["content"],
            agent.SYSTEM_PROMPT
        )

    def test_endpoint_preserved(self):

        self.analyze()

        self.assertEqual(
            self.request.call_args.args[0],
            agent.OLLAMA_URL
        )

    def test_http_error_propagation(self):

        agent_error = agent.requests.exceptions.HTTPError(
            "Simulated HTTP failure"
        )

        self.request.return_value.raise_for_status.side_effect = (
            agent_error
        )

        with self.assertRaises(
            agent.requests.exceptions.HTTPError
        ):
            self.analyze()


if __name__ == "__main__":
    unittest.main()
