from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import metrics


class MetricsTests(unittest.TestCase):
    def test_restarted_stage_excludes_prior_attempt(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            task = Path(tmp) / "task"
            task.mkdir()
            (task / "manifest.json").write_text('{"audio_file":"audio.wav"}', encoding="utf-8")
            metrics_file = Path(tmp) / "metrics.jsonl"
            config = {"processing_metrics_file": str(metrics_file),
                      "processing_speed_file": str(Path(tmp) / "speed.json")}
            for ts in ("2026-12-10T01:00:00+00:00", "2026-12-10T02:00:00+00:00"):
                with patch.object(metrics, "now_iso", return_value=ts):
                    metrics.mark_stage_started(task, "transcribe")
            with patch.object(metrics, "now_iso", return_value="2026-12-10T02:01:00+00:00"), \
                 patch.object(metrics, "_audio_duration_seconds", return_value=600):
                metrics.record_stage_finished(task, config, "transcribe")
            event = json.loads(metrics_file.read_text(encoding="utf-8"))
            self.assertEqual(event["elapsed_seconds"], 60)
            self.assertEqual(event["speed_ratio"], 0.1)
