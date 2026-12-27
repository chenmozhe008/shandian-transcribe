from __future__ import annotations

import importlib.util
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("setup_wizard", ROOT / "scripts" / "setup.py")
assert SPEC and SPEC.loader
setup_wizard = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(setup_wizard)


class SetupTests(unittest.TestCase):
    def test_quick_setup_defaults_to_transcript_without_a_key(self) -> None:
        config = {"summary_enabled": True, "summary_provider": "api"}
        with patch.object(setup_wizard, "_ask", return_value="1") as ask, \
             patch.object(setup_wizard.getpass, "getpass") as key:
            setup_wizard.configure_summary(config, "transcript")

        self.assertEqual(ask.call_args.args[1], "1")
        self.assertFalse(config["summary_enabled"])
        key.assert_not_called()

    def test_ollama_keeps_existing_api_settings_and_skips_key(self) -> None:
        config = {"summary_model": "custom-api-model", "summary_template": "interview"}
        with patch.object(setup_wizard, "_ask", return_value="2"), \
             patch.object(setup_wizard, "check_local_model", side_effect=RuntimeError("missing")), \
             patch.object(setup_wizard.shutil, "which", return_value=None), \
             patch.object(setup_wizard.getpass, "getpass") as key:
            setup_wizard.configure_summary(config, "api")

        self.assertEqual(config["summary_provider"], "ollama")
        self.assertEqual(config["ollama_model"], "qwen3:4b-instruct")
        self.assertEqual(config["summary_model"], "custom-api-model")
        self.assertEqual(config["summary_template"], "interview")
        key.assert_not_called()

    def test_prepare_local_model_skips_pull_when_ready(self) -> None:
        config: dict = {}
        with patch.object(setup_wizard, "check_local_model", return_value="qwen3:4b-instruct"), \
             patch.object(setup_wizard.subprocess, "run") as run:
            setup_wizard.prepare_local_model(config)
        self.assertEqual(config["ollama_model"], "qwen3:4b-instruct")
        run.assert_not_called()

    def test_prepare_local_model_pulls_modelscope_mirror_when_selected(self) -> None:
        config: dict = {}
        completed = unittest.mock.Mock(returncode=0)
        with patch.object(setup_wizard, "check_local_model", side_effect=RuntimeError("missing")), \
             patch.object(setup_wizard.shutil, "which", return_value="/usr/local/bin/ollama"), \
             patch.object(setup_wizard, "_ask_yes_no", return_value=True), \
             patch.object(setup_wizard, "_ask", return_value="1"), \
             patch.object(setup_wizard.subprocess, "run", return_value=completed) as run:
            setup_wizard.prepare_local_model(config)
        self.assertEqual(config["ollama_model"], setup_wizard.MODELSCOPE_OLLAMA_MODEL)
        run.assert_called_once_with(["/usr/local/bin/ollama", "pull", setup_wizard.MODELSCOPE_OLLAMA_MODEL])

    def test_existing_executable_config_is_preserved(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "config.example.json").write_text(json.dumps({
                "summary_enabled": True,
                "executables": {"lark_cli": "lark-cli", "ffmpeg": "ffmpeg"},
            }), encoding="utf-8")
            original_root = setup_wizard.ROOT
            setup_wizard.ROOT = root
            try:
                merged = setup_wizard.merged_config({
                    "executables": {"lark_cli": "C:/tools/lark-cli.cmd"},
                })
            finally:
                setup_wizard.ROOT = original_root
        self.assertEqual(merged["executables"]["lark_cli"], "C:/tools/lark-cli.cmd")
        self.assertEqual(merged["executables"]["ffmpeg"], "" if os.name == "nt" else "ffmpeg")

    def test_new_setup_saves_provisioned_folders(self) -> None:
        config = {}
        with patch.object(setup_wizard, "_ask_yes_no", return_value=True), \
             patch.object(setup_wizard, "provision", return_value=("inbox-id", "output-id")):
            setup_wizard.configure_feishu(config, {})
        self.assertEqual(config["feishu_inbox_folder_link"], "inbox-id")
        self.assertEqual(config["feishu_output_folder_link"], "output-id")

    def test_legacy_existing_setup_skips_all_writes_to_feishu(self) -> None:
        existing = {"feishu_inbox_folder_token": "legacy-id", "feishu_output_folder_token": "legacy-output"}
        config = dict(existing)
        with patch.object(setup_wizard, "_ask", side_effect=lambda label, default, **kwargs: default), \
             patch.object(setup_wizard, "provision") as provision:
            setup_wizard.configure_feishu(config, existing)
        provision.assert_not_called()
        self.assertEqual(config["feishu_inbox_folder_link"], "legacy-id")
        self.assertEqual(config["feishu_output_folder_link"], "legacy-output")

    def test_failed_provision_falls_back_to_manual_and_allows_local_output(self) -> None:
        config = {}
        with patch.object(setup_wizard, "_ask_yes_no", side_effect=[True, True]), \
             patch.object(setup_wizard, "provision", side_effect=setup_wizard.ProvisionError("拒绝")), \
             patch.object(setup_wizard, "_ask", side_effect=["manual-inbox", "-"]):
            setup_wizard.configure_feishu(config, {})
        self.assertEqual(config["feishu_inbox_folder_link"], "manual-inbox")
        self.assertEqual(config["feishu_output_folder_link"], "")

    def test_persists_absolute_cli_and_node_for_background_tasks(self) -> None:
        home = Path(tempfile.gettempdir())
        config = {"executables": {"lark_cli": "lark-cli"}}
        with patch.object(setup_wizard.shutil, "which", side_effect=[
            str(home / "npm" / "lark-cli"), str(home / "node" / "node"),
        ]):
            setup_wizard.persist_executable_paths(config)
        self.assertEqual(config["executables"]["lark_cli"], str(home / "npm" / "lark-cli"))
        self.assertEqual(config["executables"]["node"], str(home / "node" / "node"))

    def test_preserves_existing_executable_paths(self) -> None:
        executables = {"lark_cli": "C:/tools/lark-cli.cmd", "node": "C:/tools/node.exe"}
        with patch.object(setup_wizard.shutil, "which") as which:
            setup_wizard.persist_executable_paths({"executables": executables})
        which.assert_not_called()
        self.assertEqual(executables["lark_cli"], "C:/tools/lark-cli.cmd")
        self.assertEqual(executables["node"], "C:/tools/node.exe")

    def test_api_key_is_written_without_echo_or_duplicate(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            original_root = setup_wizard.ROOT
            setup_wizard.ROOT = root
            try:
                setup_wizard.write_env_key("first")
                setup_wizard.write_env_key("second")
                content = (root / ".env").read_text(encoding="utf-8")
            finally:
                setup_wizard.ROOT = original_root
        self.assertEqual(content, "DEEPSEEK_API_KEY=second\n")


if __name__ == "__main__":
    unittest.main()
