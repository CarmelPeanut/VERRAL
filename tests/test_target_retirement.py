import unittest

from contextlib import nullcontext
from copy import deepcopy
from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import patch

from config.authorization_review import TargetRecord
from config import target_retirement as retirement


class TestTargetRetirement(unittest.TestCase):

    def setUp(self):
        self.target = TargetRecord(
            address="192.168.173.11",
            name="Example Lab",
            enabled=False
        )

        self.registry = {
            "version": 1,
            "targets": [
                {
                    "address": "127.0.0.1",
                    "name": "Localhost",
                    "enabled": True
                },
                {
                    "address": self.target.address,
                    "name": self.target.name,
                    "enabled": False
                }
            ]
        }

        self.review = SimpleNamespace(
            active=(self.target,),
            active_registry=lambda: deepcopy(self.registry)
        )

        self.settings = {
            "security": {
                "authorized_target": "127.0.0.1"
            }
        }

        patches = [
            (
                retirement.pending,
                "pending_registry_transaction",
                nullcontext()
            ),
            (retirement.pending, "load_pending", {}),
            (retirement.auth, "load_registry", self.registry),
            (retirement.auth, "validate_registry", True),
            (retirement.auth, "save_registry", None),
            (retirement, "build_review", self.review),
            (retirement, "load_settings_strict", self.settings),
            (retirement, "write_review_audit", True)
        ]

        for module, name, value in patches:
            patcher = patch.object(
                module, name, return_value=value
            )

            setattr(self, name, patcher.start())
            self.addCleanup(patcher.stop)

    def retire(self, **kwargs):
        options = {
            "confirmed": True,
            "reason": "Retired owned lab device"
        }

        options.update(kwargs)

        return retirement.retire_disabled_target(
            self.target, **options
        )

    def test_successful_retirement(self):
        result = self.retire()

        self.assertTrue(result.completion_audited)

        saved = self.save_registry.call_args.args[0]

        self.assertEqual(
            saved["targets"],
            [self.registry["targets"][0]]
        )

    def test_request_and_completion_audited(self):
        self.retire()

        names = [
            call.args[0]
            for call in self.write_review_audit.call_args_list
        ]

        self.assertEqual(names, [
            "target_retirement_requested",
            "target_retirement_committed"
        ])

    def test_confirmation_required(self):
        with self.assertRaises(PermissionError):
            self.retire(confirmed=False)

        self.save_registry.assert_not_called()

    def test_reason_required(self):
        with self.assertRaises(ValueError):
            self.retire(reason="")

        self.save_registry.assert_not_called()

    def test_busy_operation_blocked(self):
        with self.assertRaises(RuntimeError):
            self.retire(scanning=True)

        self.save_registry.assert_not_called()

    def test_enabled_target_blocked(self):
        self.target = replace(self.target, enabled=True)
        self.review.active = (self.target,)

        with self.assertRaises(PermissionError):
            self.retire()

        self.save_registry.assert_not_called()

    def test_selected_target_blocked(self):
        self.settings["security"]["authorized_target"] = (
            self.target.address
        )

        with self.assertRaises(PermissionError):
            self.retire()

        self.save_registry.assert_not_called()

    def test_stale_target_blocked(self):
        self.review.active = ()

        with self.assertRaises(RuntimeError):
            self.retire()

        self.save_registry.assert_not_called()

    def test_localhost_protected(self):
        self.target = replace(
            self.target, address="127.0.0.1"
        )

        with self.assertRaises(PermissionError):
            self.retire()

        self.save_registry.assert_not_called()

    def test_audit_failure_blocks_retirement(self):
        self.write_review_audit.return_value = False

        with self.assertRaises(RuntimeError):
            self.retire()

        self.save_registry.assert_not_called()


if __name__ == "__main__":
    unittest.main()
