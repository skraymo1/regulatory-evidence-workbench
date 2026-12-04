from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from regulatory_poc.config.settings import Settings


class SettingsTests(unittest.TestCase):
    def test_offline_defaults_are_valid(self) -> None:
        with patch.dict(os.environ, {}, clear=True):
            settings = Settings.from_env()
            settings.validate()
            self.assertEqual("offline", settings.agent_mode)
            self.assertEqual("local", settings.search_mode)
            self.assertEqual("", settings.foundry_project_endpoint)

    def test_comparison_time_limits_are_wired_to_service(self) -> None:
        from regulatory_poc.runtime.regulatory import build_regulatory_service

        with tempfile.TemporaryDirectory() as root, patch.dict(os.environ, {
            "POC_COMPARISON_MODEL_TIMEOUT_SECONDS": "600",
            "POC_COMPARISON_BATCH_SECONDS": "3600",
            "POC_INDEX_PATH": str(Path(root) / "index.json"),
        }, clear=True):
            settings = Settings.from_env()
            settings.validate()
            service = build_regulatory_service(settings)
            self.assertEqual(600, service.model_timeout_seconds)
            self.assertEqual(3600, settings.comparison_batch_seconds)

    def test_comparison_time_limits_reject_invalid_values(self) -> None:
        for name in ("POC_COMPARISON_MODEL_TIMEOUT_SECONDS", "POC_COMPARISON_BATCH_SECONDS"):
            for value in ("0", "-1", "nan", "inf", "1.5", ""):
                with self.subTest(name=name, value=value), patch.dict(os.environ, {name: value}, clear=True):
                    with self.assertRaisesRegex(ValueError, name):
                        Settings.from_env()

    def test_foundry_mode_requires_explicit_project_endpoint(self) -> None:
        with patch.dict(
            os.environ,
            {"POC_AGENT_MODE": "foundry", "AZURE_AI_MODEL_DEPLOYMENT_NAME": "test-model"},
            clear=True,
        ):
            with self.assertRaisesRegex(ValueError, "FOUNDRY_PROJECT_ENDPOINT"):
                Settings.from_env().validate()

    def test_foundry_mode_requires_model_deployment(self) -> None:
        with patch.dict(
            os.environ,
            {
                "POC_AGENT_MODE": "foundry",
                "FOUNDRY_PROJECT_ENDPOINT": "https://example.test/api/projects/project",
                "AZURE_AI_MODEL_DEPLOYMENT_NAME": "",
            },
            clear=True,
        ):
            with self.assertRaisesRegex(ValueError, "AZURE_AI_MODEL_DEPLOYMENT_NAME"):
                Settings.from_env().validate()


if __name__ == "__main__":
    unittest.main()
