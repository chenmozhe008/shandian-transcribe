#!/usr/bin/env python3
"""主流程：拉取 → 转写 → 纪要 → 发布。设计成幂等单趟，跑一次推进一轮。

- launchd/cron 每 3 分钟调一次即可（见 launchd/ 目录模板）；
- 用锁文件防止上一轮还没跑完又起一轮（长录音转写可能几十分钟）；
- 发布 = 本地 Markdown（必出）+ 飞书在线文档（配了 feishu_output_folder_link 才发）。
"""

from __future__ import annotations

import json
import os
import re
import shutil
from datetime import datetime
from pathlib import Path
from typing import Any

from common import (
    configured_folder,
    document_url_from_result,
    import_markdown_as_docx,
    load_config,
    log,
    notify_feishu,
    read_status,
    resolve_path,
    update_status,
)
from document_format import render_transcript_markdown
from glossary import apply_replacements, load_glossary
from minutes import generate_minutes
from pull_inbox import pull
from transcribe import transcribe_task

# 失败态里可自动重试的（retryable=False 除外）；已完成/彻底失败的不再碰
RESUMABLE = {
    "pending": "transcribe",
    "transcribing": "transcribe",        # 上轮中断的，重跑
    "transcription_failed": "transcribe",
    "transcript_ready": "minutes",
    "summarizing": "minutes",
    "minutes_failed": "minutes",
    "minutes_ready": "publish",
    "publish_failed": "publish",
}


def task_dirs(config: dict[str, Any]) -> list[Path]:
    root = resolve_path(config.get("work_dir", "data")) / "tasks"
    if not root.is_dir():
        return []
    return sorted(p for p in root.iterdir() if p.is_dir() and (p / "manifest.json").is_file())


def append_transcript_link(minutes: str, transcript_url: str) -> str:
    if not transcript_url:
        return minutes
    return f"{minutes.rstrip()}\n\n---\n\n## 完整文字稿\n\n[打开文字稿]({transcript_url})\n"


def _portable_file_title(title: str) -> str:
    return re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", title).strip(" .")[:100].rstrip(" .") or "录音"


def _output_path(output_dir: Path, task_dir: Path, day: str, title: str, label: str) -> Path:
    basename = f"{day} {_portable_file_title(title)}"
    path = output_dir / f"{basename} - {label}.md"
    if not path.exists():
        return path
    task_name = _portable_file_title(task_dir.name)[:48]
    counter = 1
    while True:
        suffix = task_name if counter == 1 else f"{task_name}-{counter}"
        path = output_dir / f"{basename} ({suffix}) - {label}.md"
        if not path.exists():
            return path
        counter += 1


def publish_transcript(
    task_dir: Path, config: dict[str, Any], title: str, day: str, folder_token: str,
) -> tuple[Path, dict[str, Any]]:
    """Save/import the transcript independently; preserve the current pipeline state."""
    status = read_status(task_dir)
    cached_path = status.get("local_transcript_output")
    output_dir = resolve_path(config.get("output_dir", "output/minutes"))
    local_path = Path(cached_path) if cached_path else _output_path(
        output_dir, task_dir, day, title, "文字稿",
    )
    doc_path = task_dir / "transcript.md"
    if not local_path.is_file() or not doc_path.is_file():
        transcript, _ = apply_replacements(
            (task_dir / "transcript.txt").read_text(encoding="utf-8"), load_glossary(config),
        )
        doc_path.write_text(render_transcript_markdown(title, transcript, day=day), encoding="utf-8")
        local_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(doc_path, local_path)
    result: dict[str, Any] = {"data": status.get("feishu_transcript_import") or {}}
    updates: dict[str, Any] = {}
    if cached_path != str(local_path):
        updates["local_transcript_output"] = str(local_path)
    if updates:
        update_status(task_dir, status.get("status", "transcript_ready"), status.get("message", ""), **updates)
    if folder_token and not result["data"]:
        result = import_markdown_as_docx(config, doc_path, f"{day} 文字稿：{title}", folder_token)
        if not result.get("data"):
            raise RuntimeError("飞书未返回文字稿的发布信息。")
        update_status(task_dir, status.get("status", "transcript_ready"), status.get("message", ""),
                      feishu_transcript_import=result["data"], transcript_publish_error=None)
    return local_path, result


def preserve_transcript_on_minutes_failure(task_dir: Path, config: dict[str, Any]) -> None:
    """Let users see the words even when summary generation fails or is paused."""
    status = read_status(task_dir)
    if not (task_dir / "transcript.txt").is_file():
        return
    manifest = json.loads((task_dir / "manifest.json").read_text(encoding="utf-8"))
    title = str(status.get("display_title") or manifest["title"])
    try:
        publish_transcript(task_dir, config, title, datetime.now().strftime("%Y-%m-%d"),
                           configured_folder(config, "output"))
    except Exception as exc:
        error = str(exc)[:300]
        if error != status.get("transcript_publish_error"):
            update_status(task_dir, "minutes_failed", status.get("message", ""), transcript_publish_error=error)
            log(f"文字稿暂未成功发布：{error}")


def publish_task(task_dir: Path, config: dict[str, Any]) -> bool:
    manifest = json.loads((task_dir / "manifest.json").read_text(encoding="utf-8"))
    minutes_path = task_dir / "minutes.md"
    status = read_status(task_dir)
    publish_minutes = not status.get("summary_skipped", not config.get("summary_enabled", True))
    title = str(status.get("display_title") or manifest["title"])
    day = datetime.now().strftime("%Y-%m-%d")
    output_dir = resolve_path(config.get("output_dir", "output/minutes"))
    saved_minutes = status.get("local_minutes_output")
    local_path = Path(saved_minutes) if saved_minutes else _output_path(output_dir, task_dir, day, title, "智能纪要")
    folder_token = configured_folder(config, "output")
    doc_result: dict[str, Any] = {"data": status.get("feishu_import", {})}
    try:
        if publish_minutes:
            local_path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(minutes_path, local_path)
            if not saved_minutes:
                update_status(task_dir, status.get("status", "minutes_ready"), status.get("message", ""),
                              local_minutes_output=str(local_path))
        local_transcript_path, transcript_result = publish_transcript(task_dir, config, title, day, folder_token)
        primary_path = local_path if publish_minutes else local_transcript_path
        transcript_url = document_url_from_result(config, transcript_result)
        if folder_token and publish_minutes and not status.get("feishu_import"):
            minutes_publish_path = task_dir / "minutes-publish.md"
            minutes_publish_path.write_text(
                append_transcript_link(minutes_path.read_text(encoding="utf-8"), transcript_url),
                encoding="utf-8",
            )
            doc_result = import_markdown_as_docx(
                config, minutes_publish_path, f"{day} 智能纪要：{title}", folder_token,
            )
    except Exception as exc:
        update_status(task_dir, "publish_failed", f"保存或发布失败：{exc}"[:300])
        return False

    outputs = f"{local_path.name} / {local_transcript_path.name}" if publish_minutes else local_transcript_path.name
    log(f"完成：{title} -> {outputs}")
    update_status(
        task_dir, "published", "处理完成。",
        local_output=str(primary_path),
        local_transcript_output=str(local_transcript_path),
        feishu_import=doc_result.get("data", {}),
        feishu_transcript_import=transcript_result.get("data", {}),
        notification_sent=False,
    )
    notification_sent = notify_feishu(
        config, title=title, local_path=str(primary_path),
        doc_result=doc_result, transcript_doc_result=transcript_result,
    )
    if notification_sent:
        update_status(
            task_dir, "published", "处理完成。",
            notification_sent=True,
        )
    return True


def notify_failure(task_dir: Path, config: dict[str, Any]) -> None:
    """某一步失败时，把失败原因也推到飞书群，别让录音石沉大海。

    launchd 每 3 分钟重试一次失败任务，如果每次失败都发一张告警卡，
    群里一小时就是 20 张。所以按「失败状态名」去重：同一个阶段的失败
    只告警一次；等它换了阶段（比如转写修好了、纪要又失败）才会再发。
    """
    status = read_status(task_dir)
    current = str(status.get("status", ""))
    if status.get("failure_notified") == current:
        return
    try:
        manifest = json.loads((task_dir / "manifest.json").read_text(encoding="utf-8"))
        title = str(manifest.get("title") or task_dir.name)
    except Exception:
        title = task_dir.name
    notified = notify_feishu(
        config, title=title,
        local_path=str(status.get("local_transcript_output") or ""),
        transcript_doc_result={"data": status.get("feishu_transcript_import") or {}},
        error=str(status.get("error") or status.get("message") or "处理失败"),
    )
    if notified:
        update_status(
            task_dir, current, str(status.get("message", "")),
            failure_notified=current,
        )


def retry_pending_notification(task_dir: Path, config: dict[str, Any]) -> None:
    status = read_status(task_dir)
    if status.get("status") != "published" or status.get("notification_sent") is not False:
        return
    try:
        manifest = json.loads((task_dir / "manifest.json").read_text(encoding="utf-8"))
        title = str(manifest.get("title") or task_dir.name)
    except Exception:
        title = task_dir.name
    sent = notify_feishu(
        config,
        title=title,
        local_path=str(status.get("local_output") or ""),
        doc_result={"data": status.get("feishu_import", {})},
        transcript_doc_result={"data": status.get("feishu_transcript_import", {})},
    )
    if sent:
        update_status(
            task_dir, "published", str(status.get("message") or "处理完成。"),
            notification_sent=True,
        )


def run_once(config: dict[str, Any]) -> None:
    pulled = pull(config)
    if pulled:
        log(f"拉取 {pulled} 个新录音。")
    for task_dir in task_dirs(config):
        status = read_status(task_dir)
        if status.get("status") == "published":
            retry_pending_notification(task_dir, config)
            continue
        stage = RESUMABLE.get(str(status.get("status", "pending")))
        if stage is None or status.get("retryable") is False:
            if status.get("status") == "minutes_failed":
                preserve_transcript_on_minutes_failure(task_dir, config)
            continue
        if stage == "transcribe":
            if not transcribe_task(task_dir, config):
                notify_failure(task_dir, config)
                continue
            stage = "minutes"
        if stage == "minutes":
            if not generate_minutes(task_dir, config):
                preserve_transcript_on_minutes_failure(task_dir, config)
                notify_failure(task_dir, config)
                continue
            stage = "publish"
        if stage == "publish":
            if not publish_task(task_dir, config):
                notify_failure(task_dir, config)


def _lock_pid(lock_path: Path) -> int:
    try:
        raw = lock_path.read_text(encoding="utf-8").strip()
        if raw.startswith("{"):
            return int(json.loads(raw).get("pid") or 0)
        return int(raw)
    except (OSError, ValueError, json.JSONDecodeError, TypeError):
        return 0


def _windows_pid_is_running(pid: int, kernel32: Any, get_last_error: Any) -> bool:
    # A handle can still be opened after exit. A zero-time wait distinguishes an
    # exited process object from an active one, even when it returned code 259.
    from ctypes import wintypes

    kernel32.OpenProcess.argtypes = (wintypes.DWORD, wintypes.BOOL, wintypes.DWORD)
    kernel32.OpenProcess.restype = wintypes.HANDLE
    kernel32.WaitForSingleObject.argtypes = (wintypes.HANDLE, wintypes.DWORD)
    kernel32.WaitForSingleObject.restype = wintypes.DWORD
    kernel32.CloseHandle.argtypes = (wintypes.HANDLE,)
    kernel32.CloseHandle.restype = wintypes.BOOL
    handle = kernel32.OpenProcess(0x00100000, False, pid)  # SYNCHRONIZE
    if not handle:
        return get_last_error() != 87  # ERROR_INVALID_PARAMETER: PID no longer exists
    try:
        return kernel32.WaitForSingleObject(handle, 0) != 0  # WAIT_OBJECT_0: exited
    finally:
        kernel32.CloseHandle(handle)


def _pid_is_running(pid: int) -> bool:
    if not 0 < pid <= 0xFFFFFFFF:
        return False
    if pid == os.getpid():
        return True
    if os.name == "nt":
        import ctypes

        return _windows_pid_is_running(pid, ctypes.WinDLL("kernel32", use_last_error=True),
                                       ctypes.get_last_error)
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    except OSError:
        return False
    return True


def acquire_run_lock(lock_path: Path, *, fallback_max_age: int) -> bool:
    """原进程已死就立即清锁，让断电/重启后的任务马上续跑。"""
    lock_path.parent.mkdir(parents=True, exist_ok=True)
    for _attempt in range(2):
        try:
            descriptor = os.open(lock_path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError:
            pid = _lock_pid(lock_path)
            try:
                age = datetime.now().timestamp() - lock_path.stat().st_mtime
            except OSError:
                continue
            if pid and _pid_is_running(pid):
                return False
            if not pid and age < fallback_max_age:
                return False
            log("发现上轮遗留锁，原进程已结束，清锁后继续。")
            lock_path.unlink(missing_ok=True)
            continue
        with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
            json.dump({"pid": os.getpid(), "created_at": datetime.now().isoformat()}, handle)
        return True
    return False


def release_run_lock(lock_path: Path) -> None:
    if _lock_pid(lock_path) == os.getpid():
        lock_path.unlink(missing_ok=True)


def main() -> int:
    config = load_config()
    lock_path = resolve_path(config.get("work_dir", "data")) / "state" / "run.lock"
    max_age = int(config.get("transcription_timeout_seconds", 14400)) + 600
    if not acquire_run_lock(lock_path, fallback_max_age=max_age):
        log("上一轮还在运行，本轮跳过。")
        return 0
    try:
        run_once(config)
    finally:
        release_run_lock(lock_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
