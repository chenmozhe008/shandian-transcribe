from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import common  # noqa: E402
import minutes  # noqa: E402
import run  # noqa: E402
import transcribe  # noqa: E402


class RunTests(unittest.TestCase):
    def test_transcript_only_publishes_one_document(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            task = base / "task"
            task.mkdir()
            common.atomic_write_json(task / "manifest.json", {"title": "测试录音"})
            (task / "transcript.txt").write_text("今天讨论方案。", encoding="utf-8")
            config = {"summary_enabled": False, "output_dir": str(base / "output")}
            with patch.object(minutes, "call_llm") as cloud, \
                 patch.object(run, "configured_folder", return_value="folder"), \
                 patch.object(run, "import_markdown_as_docx", return_value={"data": {"url": "https://example.feishu.cn/docx/transcript"}}) as importer, \
                 patch.object(run, "notify_feishu", return_value=True):
                self.assertTrue(minutes.generate_minutes(task, config))
                self.assertTrue(run.publish_task(task, config))
            cloud.assert_not_called()
            importer.assert_called_once()
            self.assertEqual(len(list((base / "output").glob("*.md"))), 1)
            self.assertIn("文字稿", common.read_status(task)["local_output"])
            self.assertTrue(common.read_status(task)["summary_skipped"])

    def test_same_title_recordings_keep_separate_local_documents(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            config = {"output_dir": str(base / "output"), "feishu_notify_mode": "off"}
            paths = []
            for index in (1, 2):
                task = base / f"task-{index}"
                task.mkdir()
                common.atomic_write_json(task / "manifest.json", {"title": "同名周会"})
                (task / "transcript.txt").write_text(f"测试原话 {index}。", encoding="utf-8")
                (task / "minutes.md").write_text(f"纪要 {index}。", encoding="utf-8")
                self.assertTrue(run.publish_task(task, config))
                status = common.read_status(task)
                paths.append((status["local_output"], status["local_transcript_output"]))
            self.assertEqual(len(set(sum((list(pair) for pair in paths), []))), 4)
            self.assertIn("原话 1", Path(paths[0][1]).read_text(encoding="utf-8"))
            self.assertIn("纪要 1", Path(paths[0][0]).read_text(encoding="utf-8"))

    def test_funasr_starts_one_worker_with_optional_acceleration(self) -> None:
        task = Path("task")
        model = "models/campplus.onnx"
        config = {"local_asr": {
            "funasr_cpu_threads": 1,
            "funasr_speaker_cpu_threads": 4,
            "funasr_campplus_onnx_model": model,
        }}
        with patch.object(transcribe, "run_command") as command:
            self.assertEqual(transcribe.run_funasr(task, task / "audio.wav", config), "funasr-sensevoice")

        command.assert_called_once()
        self.assertEqual(command.call_args.args[0][-6:], [
            "--cpu-threads", "1", "--speaker-cpu-threads", "4",
            "--campplus-onnx-model", str(transcribe.resolve_path(model)),
        ])

    def test_dead_process_lock_is_cleared_immediately(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            lock = Path(tmp) / "run.lock"
            lock.write_text(json.dumps({"pid": 99999999}), encoding="utf-8")
            with patch.object(run, "_pid_is_running", return_value=False):
                self.assertTrue(run.acquire_run_lock(lock, fallback_max_age=999999))
            self.assertEqual(run._lock_pid(lock), os.getpid())
            run.release_run_lock(lock)
            self.assertFalse(lock.exists())

    def test_live_process_lock_is_kept(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            lock = Path(tmp) / "run.lock"
            lock.write_text(json.dumps({"pid": os.getpid()}), encoding="utf-8")
            self.assertFalse(run.acquire_run_lock(lock, fallback_max_age=1))
            self.assertTrue(lock.exists())

    def test_windows_checks_process_signal_and_keeps_denied_lock(self) -> None:
        # A process handle remains valid after the process has already exited.
        kernel = Mock()
        kernel.OpenProcess.return_value = 0x123456789
        kernel.WaitForSingleObject.return_value = 0
        self.assertFalse(run._windows_pid_is_running(100, kernel, lambda: 0))
        kernel.WaitForSingleObject.assert_called_once_with(0x123456789, 0)
        kernel.CloseHandle.assert_called_once_with(0x123456789)
        for result in (258, 0xFFFFFFFF):
            kernel.WaitForSingleObject.return_value = result
            self.assertTrue(run._windows_pid_is_running(100, kernel, lambda: 0))
        kernel.OpenProcess.return_value = None
        self.assertTrue(run._windows_pid_is_running(100, kernel, lambda: 5))
        self.assertFalse(run._windows_pid_is_running(100, kernel, lambda: 87))

    @unittest.skipUnless(os.name == "nt", "requires the Windows process API")
    def test_windows_signaled_process_with_open_handle_is_not_running(self) -> None:
        import subprocess
        process = subprocess.Popen([sys.executable, "-c", "raise SystemExit(0)"])
        process.wait(timeout=15)  # Popen retains the original process handle.
        self.assertFalse(run._pid_is_running(process.pid))

    def test_truncated_minutes_do_not_hide_transcript_or_duplicate_it_on_recovery(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            task = base / "data" / "tasks" / "demo"
            task.mkdir(parents=True)
            (task / "transcript.txt").write_text("[00:00:01] 原话。", encoding="utf-8")
            common.atomic_write_json(task / "manifest.json", {"title": "项目：短会/录音"})
            common.update_status(task, "transcript_ready", "转写完成。")
            config = {"work_dir": str(base / "data"), "output_dir": str(base / "out"),
                      "summary_enabled": True}
            with patch.object(run, "pull", return_value=0), \
                 patch.object(run, "configured_folder", return_value="folder"), \
                 patch.object(run, "import_markdown_as_docx", side_effect=[
                     {"data": {"url": "https://example.feishu.cn/docx/transcript"}},
                     {"data": {"url": "https://example.feishu.cn/docx/minutes"}},
                 ]) as importer, \
                 patch.object(run, "notify_feishu", return_value=True), \
                 patch.dict(os.environ, {"DEEPSEEK_API_KEY": "test-key"}), \
                 patch.object(minutes, "call_llm", side_effect=minutes.SummaryTruncatedError("截断")):
                run.run_once(config)
                run.run_once(config)
                partial = common.read_status(task)
                self.assertEqual(partial["status"], "minutes_failed")
                self.assertFalse(partial["retryable"])
                path = Path(partial["local_transcript_output"])
                self.assertIn("原话。", path.read_text(encoding="utf-8"))
                self.assertNotIn(":", path.name)
                self.assertNotIn("/", path.name)
                self.assertEqual(importer.call_count, 1)
                self.assertEqual(len(list((base / "out").glob("*.md"))), 1)
                (task / "minutes.md").write_text("# 恢复后的纪要", encoding="utf-8")
                common.update_status(task, "minutes_ready", "智能纪要已生成。", retryable=True,
                                     display_title="模型生成的新标题")
                run.run_once(config)
                self.assertEqual(importer.call_count, 2)
            self.assertEqual(common.read_status(task)["status"], "published")
            self.assertEqual(len(list((base / "out").glob("*.md"))), 2)

    def test_published_task_retries_only_notification(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            task = Path(tmp)
            common.atomic_write_json(task / "manifest.json", {"title": "测试"})
            common.atomic_write_json(task / "status.json", {
                "status": "published",
                "message": "处理完成。",
                "notification_sent": False,
                "local_output": "/tmp/demo.md",
                "feishu_import": {"url": "https://example.feishu.cn/docx/demo"},
            })
            with patch.object(run, "notify_feishu", return_value=True) as notify:
                run.retry_pending_notification(task, {})
            notify.assert_called_once()
            status = common.read_status(task)
            self.assertTrue(status["notification_sent"])
            self.assertEqual(status["status"], "published")

    def test_simulated_pipeline_reaches_published(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            task = base / "data" / "tasks" / "demo"
            task.mkdir(parents=True)
            (task / "audio.m4a").write_bytes(b"fake-audio")
            common.atomic_write_json(task / "manifest.json", {
                "id": "demo",
                "title": "20260710 录音-1200",
                "audio_file": "audio.m4a",
            })
            common.update_status(task, "pending", "等待转写。")

            config = {
                "work_dir": str(base / "data"),
                "output_dir": str(base / "output"),
                "summary_enabled": True,
                "summary_template": "meeting",
                "summary_api_key_env": "TEST_SUMMARY_KEY",
                "feishu_notify_mode": "direct",
            }

            def fake_transcribe(task_dir: Path, _config: dict) -> bool:
                (task_dir / "transcript.txt").write_text(
                    "[00:00:00] 今天讨论场地确认和剪辑反馈。",
                    encoding="utf-8",
                )
                common.update_status(task_dir, "transcript_ready", "转写完成。")
                return True

            summary = (
                "# 拍摄场地与剪辑反馈\n\n"
                "## 智能纪要\n讨论了场地确认和剪辑反馈。\n\n"
                "## 待办\n- [ ] 周三前确认场地。\n"
            )
            with patch.object(run, "pull", return_value=0), \
                 patch.object(run, "transcribe_task", side_effect=fake_transcribe), \
                 patch.object(minutes, "call_llm", return_value=summary), \
                 patch.object(run, "notify_feishu", return_value=True), \
                 patch.dict(os.environ, {"TEST_SUMMARY_KEY": "test-key"}):
                run.run_once(config)

            status = common.read_status(task)
            self.assertEqual(status["status"], "published")
            self.assertTrue(status["notification_sent"])
            self.assertEqual(status["display_title"], "拍摄场地与剪辑反馈")
            outputs = list((base / "output").glob("*.md"))
            self.assertEqual(len(outputs), 2)
            self.assertTrue(any("智能纪要" in path.name for path in outputs))
            self.assertTrue(any("文字稿" in path.name for path in outputs))

    def test_publish_creates_two_documents_and_links_minutes_to_transcript(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            task = Path(tmp) / "task"
            task.mkdir()
            common.atomic_write_json(task / "manifest.json", {"title": "项目短会"})
            (task / "minutes.md").write_text("# 项目短会\n\n## 智能纪要\n结论。", encoding="utf-8")
            (task / "transcript.txt").write_text("[00:00:00] 原始发言。", encoding="utf-8")
            imports = [
                {"data": {"url": "https://example.feishu.cn/docx/transcript"}},
                {"data": {"url": "https://example.feishu.cn/docx/minutes"}},
            ]
            with patch.object(run, "configured_folder", return_value="folder"), \
                 patch.object(run, "import_markdown_as_docx", side_effect=imports) as importer, \
                 patch.object(run, "notify_feishu", return_value=True) as notify:
                self.assertTrue(run.publish_task(task, {"output_dir": str(Path(tmp) / "output")}))
            self.assertEqual(importer.call_count, 2)
            self.assertIn("文字稿：项目短会", importer.call_args_list[0].args[2])
            published_minutes = task / "minutes-publish.md"
            self.assertIn("打开文字稿", published_minutes.read_text(encoding="utf-8"))
            notify.assert_called_once()
            self.assertEqual(
                notify.call_args.kwargs["transcript_doc_result"]["data"]["url"],
                "https://example.feishu.cn/docx/transcript",
            )


if __name__ == "__main__":
    unittest.main()
