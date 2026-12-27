from __future__ import annotations

import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import run_launcher


class RunLauncherTests(unittest.TestCase):
    def test_exit_status_reaches_the_scheduler_and_errors_are_logged(self) -> None:
        cases = [(0, "", None), (7, "code 7", None),
                 (1, "Scheduler launch failed", subprocess.TimeoutExpired("python", 0))]
        for code, message, error in cases:
            with self.subTest(code=code), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                result = subprocess.CompletedProcess([], code)
                with patch.object(run_launcher, "ROOT", root), \
                     patch.object(run_launcher.subprocess, "run", return_value=result, side_effect=error):
                    self.assertEqual(run_launcher.main(), code)
                report = (root / "logs" / "run.err.log").read_text(encoding="utf-8")
                if message:
                    self.assertIn(message, report)
                else:
                    self.assertEqual(report, "")

    def test_env_forces_utf8_for_scheduler_child(self) -> None:
        with patch.dict(run_launcher.os.environ, {}, clear=True):
            env = run_launcher._env()
        self.assertEqual(env["PYTHONUTF8"], "1")
        self.assertEqual(env["PYTHONIOENCODING"], "utf-8")
