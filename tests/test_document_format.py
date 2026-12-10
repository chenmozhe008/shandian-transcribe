from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from document_format import render_transcript_markdown
from minutes import omit_empty_summary_sections


class DocumentFormatTests(unittest.TestCase):
    def test_transcript_preserves_original_utterances_and_timestamps(self) -> None:
        transcript = (
            "[00:00:00] 说话人1：讨论重点 *不要粗体*。\n"
            "[00:01:06] 说话人1：还有一项。\n"
            "[01:01:04] 说话人2：确认。\n"
        )
        rendered = render_transcript_markdown("项目 [试稿]", transcript, day="2026-12-10")
        self.assertTrue(rendered.startswith("# 2026-12-10 完整文字稿：项目 \\[试稿\\]"))
        self.assertIn("**说话人 1**　00:00:00\n\n讨论重点 \\*不要粗体\\*。", rendered)
        self.assertIn("00:01:06\n\n还有一项。", rendered)
        self.assertIn("**说话人 2**　01:01:04\n\n确认。", rendered)
        self.assertEqual(rendered.count("说话人 1"), 1)

    def test_no_claim_of_multiple_speakers_or_guessed_time(self) -> None:
        rendered = render_transcript_markdown(
            "口述", "原始说明\n[00:00:59] 说话人1：第二段\n"
        )
        self.assertNotIn("说话人", rendered)
        self.assertIn("原始说明", rendered)
        self.assertIn("00:00:59\n\n第二段", rendered)
        self.assertNotIn("00:00:00", rendered)

    def test_without_content_prunes_only_optional_sections(self) -> None:
        markdown = (
            "# 会议纪要\n\n## 总结\n推进设计。\n\n"
            "## 待办\n\n- [ ] 无明确行动项。\n\n"
            "## 智能章节\n\n### [00:01:04] 设计\n展开说明。\n\n"
            "## 关键决策\n\n## 金句时刻\n\n无。\n\n"
            "## 自定义\n无。\n"
        )
        result = omit_empty_summary_sections(markdown)
        self.assertNotIn("## 待办", result)
        self.assertNotIn("## 关键决策", result)
        self.assertNotIn("## 金句时刻", result)
        self.assertIn("### [00:01:04] 设计", result)
        self.assertIn("## 自定义\n无。", result)
