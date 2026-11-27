from __future__ import annotations

import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "transcribe_funasr_module",
    ROOT / "scripts" / "transcribe_funasr.py",
)
assert SPEC and SPEC.loader
transcribe_funasr = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(transcribe_funasr)


class TranscribeFunASRTests(unittest.TestCase):
    def test_wav_conversion_only_runs_for_manual_fallback(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp)
            segments = [{"id": 1, "start": 1.0, "end": 2.0, "speaker": "speaker_1", "text": "测试"}]
            argv = ["transcribe_funasr.py", "--audio", str(output / "audio.m4a"), "--output-dir", temp]
            with patch.object(sys, "argv", argv), \
                 patch.dict(sys.modules, {"funasr": Mock()}), \
                 patch.object(transcribe_funasr, "official_sensevoice_segments", side_effect=[segments, []]), \
                 patch.object(transcribe_funasr, "manual_sensevoice_segments", return_value=segments) as manual, \
                 patch.object(transcribe_funasr.subprocess, "run") as ffmpeg:
                self.assertEqual(transcribe_funasr.main(), 0)
                ffmpeg.assert_not_called()
                manual.assert_not_called()
                self.assertEqual(transcribe_funasr.main(), 0)

            ffmpeg.assert_called_once()
            manual.assert_called_once()
            self.assertEqual(ffmpeg.call_args.args[0][-1], manual.call_args.args[-1])
            self.assertFalse(Path(manual.call_args.args[-1]).parent.exists())

    def test_campplus_falls_back_after_onnx_failure(self) -> None:
        numpy, ort, torch = Mock(), Mock(), Mock()
        numpy.isfinite.return_value.all.return_value = True
        numpy.allclose.return_value = True
        session = ort.InferenceSession.return_value
        features = Mock(shape=(2, 100, 80))
        embedding = Mock(shape=(2, 192))
        session.run.side_effect = [[embedding], RuntimeError("provider failure")]
        torch_forward = Mock()

        with patch.dict(sys.modules, {"numpy": numpy, "onnxruntime": ort, "torch": torch}), \
             patch.object(sys, "stderr"):
            forward = transcribe_funasr.with_onnx_campplus(torch_forward, "campplus.onnx", 4)
            self.assertIs(forward(features), torch.from_numpy.return_value)
            self.assertIs(forward(features), torch_forward.return_value)
            self.assertIs(forward(features), torch_forward.return_value)

        self.assertEqual(session.run.call_count, 2)
        self.assertEqual(torch_forward.call_count, 3)
        numpy.allclose.assert_called_once()

    def test_clean_text_preserves_terminal_chinese_punctuation(self) -> None:
        self.assertEqual(
            transcribe_funasr.clean_text("今天确认方案，明天开始执行。"),
            "今天确认方案，明天开始执行。",
        )

    def test_clean_text_removes_leading_noise_but_not_final_question_mark(self) -> None:
        self.assertEqual(
            transcribe_funasr.clean_text(" . ，这个方案什么时候确认？"),
            "这个方案什么时候确认？",
        )

    def test_clean_text_removes_sensevoice_tags_and_collapses_repeats(self) -> None:
        self.assertEqual(
            transcribe_funasr.clean_text("<|zh|><|NEUTRAL|>测试测试测试。"),
            "测试。",
        )


if __name__ == "__main__":
    unittest.main()
