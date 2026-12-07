from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from glossary import apply_replacements, glossary_prompt_block, load_glossary
from minutes import build_prompt


class GlossaryTests(unittest.TestCase):
    def test_missing_or_unset_glossary_is_noop(self) -> None:
        self.assertEqual(load_glossary({}), {})
        self.assertEqual(load_glossary({"glossary_file": "does-not-exist.json"}), {})
        text, applied = apply_replacements("今天聊了 Deep Sake", {})
        self.assertEqual(text, "今天聊了 Deep Sake")
        self.assertEqual(applied, [])
        self.assertEqual(glossary_prompt_block({}), "")

    def test_longest_first_replacements_and_prompt_injection(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            glossary_path = Path(temp) / "glossary.json"
            glossary_path.write_text(json.dumps({
                "replacements": {
                    "Deep Sake": "DeepSeek",
                    "Deep Sake Pro": "DeepSeek Pro",
                },
                "preferred_terms": ["DeepSeek", "FunASR", "deepseek"],
            }, ensure_ascii=False), encoding="utf-8")

            config = {"glossary_file": str(glossary_path)}
            glossary = load_glossary(config)
            updated, applied = apply_replacements(
                "我们对比了 Deep Sake Pro 和 Deep Sake。",
                glossary,
            )

            self.assertEqual(updated, "我们对比了 DeepSeek Pro 和 DeepSeek。")
            self.assertEqual(len(applied), 2)

            prompt = build_prompt(
                {"title": "周会"},
                updated,
                config=config,
            )
            self.assertIn("用户术语表", prompt)
            self.assertIn("DeepSeek、FunASR", prompt)


if __name__ == "__main__":
    unittest.main()
