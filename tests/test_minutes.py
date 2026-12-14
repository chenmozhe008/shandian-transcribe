from __future__ import annotations

import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import minutes  # noqa: E402
import local_summary  # noqa: E402
from common import SUMMARY_TEMPLATES, read_status  # noqa: E402


class MinutesTests(unittest.TestCase):
    def test_truncated_api_notes_can_recover_without_retranscribing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            task = Path(tmp)
            (task / "manifest.json").write_text('{"title": "测试录音"}', encoding="utf-8")
            source = task / "transcript.txt"
            source.write_text("今天确认使用方案甲。", encoding="utf-8")
            config = {"summary_provider": "api", "work_dir": tmp}
            truncated = {"choices": [{"message": {"content": "半份纪要"}, "finish_reason": "length"}]}
            complete = {"choices": [{"message": {"content": "# 测试录音\n\n完整纪要"}, "finish_reason": "stop"}]}
            responses = [io.BytesIO(json.dumps(reply).encode("utf-8")) for reply in (truncated, complete)]
            with patch.dict(os.environ, {"DEEPSEEK_API_KEY": "fake"}), \
                 patch.object(minutes.urllib.request, "urlopen", side_effect=responses) as request:
                self.assertFalse(minutes.generate_minutes(task, config))
                self.assertEqual(request.call_count, 1)
                sent_body = json.loads(request.call_args.args[0].data)
                self.assertEqual(sent_body["max_tokens"], 16000)
                self.assertEqual(sent_body["thinking"], {"type": "enabled"})
                self.assertEqual(sent_body["reasoning_effort"], "low")
                status = read_status(task)
                self.assertEqual(status["status"], "minutes_failed")
                self.assertFalse(status["retryable"])
                self.assertFalse((task / "minutes.md").exists())

                self.assertTrue(minutes.generate_minutes(task, {**config, "summary_max_tokens": 14000}))
                self.assertEqual(json.loads(request.call_args.args[0].data)["max_tokens"], 14000)
            status = read_status(task)
            self.assertEqual(status["status"], "minutes_ready")
            self.assertTrue(status["retryable"])
            self.assertIn("完整纪要", (task / "minutes.md").read_text(encoding="utf-8"))
            self.assertEqual(source.read_text(encoding="utf-8"), "今天确认使用方案甲。")

    def test_ollama_summary_uses_existing_task_output_without_api_key(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            task = Path(tmp)
            (task / "manifest.json").write_text('{"title": "测试录音"}', encoding="utf-8")
            (task / "transcript.txt").write_text("今天确认使用方案甲。", encoding="utf-8")
            responses = [
                {"models": [{"name": "qwen3:4b-instruct", "size": 1234}]},
                {"message": {"content": "# 方案评审纪要\n\n## 智能纪要\n确认使用方案甲。"}},
            ]
            with patch.object(local_summary, "_request", side_effect=responses) as request, \
                 patch.object(minutes, "call_llm") as cloud:
                self.assertTrue(minutes.generate_minutes(task, {
                    "summary_provider": "ollama",
                    "work_dir": tmp,
                }))
            cloud.assert_not_called()
            self.assertEqual(request.call_args.args[1], "/api/chat")
            self.assertIn("今天确认使用方案甲。", request.call_args.kwargs["data"]["messages"][0]["content"])
            self.assertEqual(json.loads((task / "status.json").read_text(encoding="utf-8"))["status"], "minutes_ready")
            notes = (task / "minutes.md").read_text(encoding="utf-8")
            self.assertIn("方案评审纪要", notes)
            self.assertIn("本地 AI 生成的纪要草稿", notes)

    def test_ollama_remote_model_is_rejected_before_sending_transcript(self) -> None:
        with patch.object(local_summary, "_request", return_value={"models": [{
            "name": "qwen3:4b-instruct", "size": 1234, "remote_host": "https://ollama.com",
        }]}) as request:
            with self.assertRaisesRegex(RuntimeError, "本地模型"):
                local_summary.summarize_locally("私密内容", {})
        request.assert_called_once_with({}, "/api/tags")

    def test_ollama_rejects_cut_off_output(self) -> None:
        with patch.object(local_summary, "_request", side_effect=[
            {"models": [{"name": "qwen3:4b-instruct", "size": 1234}]},
            {"message": {"content": "半成品"}, "done_reason": "length"},
        ]):
            with self.assertRaisesRegex(RuntimeError, "未输出完整纪要"):
                local_summary.summarize_locally("逐字稿", {})

    def test_each_builtin_template_is_loadable(self) -> None:
        for template in SUMMARY_TEMPLATES:
            with self.subTest(template=template):
                prompt = minutes.build_prompt(
                    {"title": "测试"},
                    "[00:00:00] 测试内容",
                    {"summary_template": template},
                )
                self.assertIn("本次文稿类型要求", prompt)
                self.assertGreater(len(prompt), 500)

    def test_custom_prompt_file_is_applied(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            custom = Path(tmp) / "custom.md"
            custom.write_text("重点提取行业术语和明确风险。", encoding="utf-8")
            prompt = minutes.build_prompt(
                {"title": "测试"},
                "[00:00:00] 测试内容",
                {"summary_prompt_file": str(custom)},
            )
        self.assertIn("重点提取行业术语和明确风险", prompt)

    def test_single_speaker_labels_are_removed(self) -> None:
        transcript = "[00:00:00] 说话人1：今天讨论方案。"
        summary = "说话人1：建议先做测试。发言人1：随后发布。"
        cleaned = minutes.suppress_single_speaker_labels(summary, transcript)
        self.assertNotIn("说话人1", cleaned)
        self.assertNotIn("发言人1", cleaned)

    def test_multiple_speaker_labels_are_kept(self) -> None:
        transcript = "说话人1：方案一。\n说话人2：同意。"
        summary = "说话人1：提出方案；说话人2：表示同意。"
        self.assertEqual(minutes.suppress_single_speaker_labels(summary, transcript), summary)

    def test_summary_speaker_aliases_are_consistent_and_protect_source_sections(self) -> None:
        summary = """# 项目讨论

## 智能纪要
说话人2提出方案。

## 主题大纲
- 说话人1表示同意，发言人2方负责推进。

## 待办
- [ ] speaker_2整理资料，speaker_1确认。

## 智能章节
### [00:00:00] 方案讨论
说话人1回应说话人2。

## 金句时刻
> 说话人2：先把原型跑通。
"""

        cleaned = minutes.neutralize_summary_speaker_numbers(summary)

        self.assertIn("一方提出方案", cleaned)
        self.assertIn("另一方表示同意，一方负责推进", cleaned)
        self.assertIn("一方整理资料，另一方确认", cleaned)
        self.assertIn("说话人1回应说话人2", cleaned)
        self.assertIn("说话人2：先把原型跑通", cleaned)
        self.assertNotIn("一方方", cleaned)

    def test_single_summary_alias_uses_neutral_phrase(self) -> None:
        summary = "# 记录\n\n## 智能纪要\n说话人3提出先做测试。\n"
        self.assertIn(
            "有发言人提出先做测试",
            minutes.neutralize_summary_speaker_numbers(summary),
        )


if __name__ == "__main__":
    unittest.main()
