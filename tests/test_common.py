from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import common  # noqa: E402


class CommonTests(unittest.TestCase):
    def test_child_utf8_survives_non_utf8_locale(self) -> None:
        payload = b'{"name":"' + "录音收件箱".encode() + b'"}\n'
        reply = common.run_command(
            [sys.executable, "-c", f"import sys; sys.stdout.buffer.write({payload!r})"],
            extra_env={"PYTHONIOENCODING": "cp936"},
        )
        self.assertIn("录音收件箱", reply.stdout)

    def test_folder_link_is_converted_to_token(self) -> None:
        self.assertEqual(
            common.folder_token_from("https://example.feishu.cn/drive/folder/FldbExample?from=home"),
            "FldbExample",
        )

    def test_current_user_open_id_is_detected(self) -> None:
        payload = {
            "identities": {
                "user": {"available": True, "openId": "ou_test_user"},
            },
        }
        with patch.object(common, "lark_auth_status", return_value=payload):
            self.assertEqual(common.current_user_open_id({}), "ou_test_user")

    def test_direct_notification_uses_lark_cli_and_two_document_links(self) -> None:
        config = {
            "feishu_notify_mode": "direct",
            "feishu_notify_user_id": "ou_test_user",
            "executables": {"lark_cli": "lark-cli"},
        }
        with patch.object(common, "run_command") as sender:
            sent = common.notify_feishu(
                config,
                title="项目短会",
                doc_result={"data": {"url": "https://example.feishu.cn/docx/demo"}},
                transcript_doc_result={"data": {"url": "https://example.feishu.cn/docx/transcript"}},
            )
        self.assertTrue(sent)
        (command,) = sender.call_args.args
        self.assertIn("+messages-send", command)
        self.assertIn("ou_test_user", command)
        self.assertIn("interactive", command)
        self.assertEqual(command[command.index("--content") + 1], "-")
        card = json.loads(sender.call_args.kwargs["stdin_text"])
        self.assertEqual(card["header"]["title"]["content"], "录音转写和纪要已完成")
        self.assertEqual(
            [(b["text"]["content"], b["url"]) for b in card["elements"][-1]["actions"]],
            [("打开智能纪要", "https://example.feishu.cn/docx/demo"),
             ("打开完整文字稿", "https://example.feishu.cn/docx/transcript")],
        )

    def test_explicit_card_rejection_falls_back_but_ambiguous_failure_does_not(self) -> None:
        config = {"feishu_notify_mode": "direct", "feishu_notify_user_id": "ou_example"}
        with patch.object(common, "run_command", side_effect=[
            RuntimeError("command failed\ninteractive card not supported"), None,
        ]) as sender:
            self.assertTrue(common.notify_feishu(config, title="录音"))
            self.assertEqual(sender.call_count, 2)
            self.assertIn("--markdown", sender.call_args.args[0])
        with patch.object(common, "run_command", side_effect=subprocess.TimeoutExpired("lark-cli", 60)) as sender:
            self.assertFalse(common.notify_feishu(config, title="录音"))
            sender.assert_called_once()

    def test_doc_link_is_not_accepted_as_folder(self) -> None:
        self.assertEqual(common.folder_token_from("https://team.feishu.cn/docx/Example"), "")
        self.assertEqual(common.folder_token_from("https://feishu.cn.example.org/drive/folder/Test"), "")
        self.assertEqual(common.folder_token_from("folder-demo"), "folder-demo")

    def test_partial_failure_notification_links_saved_transcript(self) -> None:
        notice = common._notification_markdown(
            title="短会", error="纪要截断",
            transcript_url="https://example.feishu.cn/docx/transcript",
        )
        self.assertIn("文字稿已保存", notice)
        self.assertIn("[打开完整文字稿](https://example.feishu.cn/docx/transcript)", notice)
        self.assertNotIn("录音处理已完成", notice)

    def test_legacy_webhook_config_remains_supported(self) -> None:
        config = {"feishu_notify_webhook": "https://example.invalid/hook"}
        with patch.object(common, "_send_webhook_notification", return_value=True) as sender:
            self.assertTrue(common.notify_feishu(config, title="旧配置"))
        sender.assert_called_once()

    def test_disabled_notification_is_already_handled(self) -> None:
        self.assertTrue(common.notify_feishu({"feishu_notify_mode": "off"}, title="测试"))


if __name__ == "__main__":
    unittest.main()
