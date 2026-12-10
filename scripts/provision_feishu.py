"""首次安装时，在本人已授权的飞书云盘准备录音文件夹。"""

import json
import subprocess
from pathlib import Path
from typing import Any

from common import lark_auth_status, lark_json

ROOT_NAME = "闪电录音转写"
INBOX_NAME = "录音收件箱"
RESULTS_NAME = "录音结果"
GUIDE_NAME = "使用说明.txt"


class ProvisionError(RuntimeError):
    """简明提示，不输出飞书凭据或私有路径。"""


def _data(payload: dict[str, Any]) -> dict[str, Any]:
    data = payload.get("data")
    if payload.get("ok") is False or payload.get("code", 0) != 0 or not isinstance(data, dict):
        raise ProvisionError("飞书没有确认操作成功。")
    return data


def _list(config: dict[str, Any], token: str) -> list[dict[str, Any]]:
    all_files: list[dict[str, Any]] = []
    params: dict[str, Any] = {"folder_token": token, "page_size": 200}
    seen: set[str] = set()
    for _ in range(100):
        data = _data(lark_json(config, [
            "drive", "files", "list", "--as", "user", "--params", json.dumps(params),
        ], timeout=60))
        files = data.get("files")
        if files is None and data.get("has_more") is False:
            files = []
        if not isinstance(files, list) or any(not isinstance(item, dict) for item in files):
            break
        all_files.extend(files)
        if data.get("has_more") is False:
            return all_files
        next_page = data.get("next_page_token") or data.get("page_token")
        if data.get("has_more") is not True or not isinstance(next_page, str) or not next_page or next_page in seen:
            break
        seen.add(next_page)
        params["page_token"] = next_page
    raise ProvisionError("没有读到完整目录，为避免重复创建已停止。")


def _unique(entries: list[dict[str, Any]], name: str, kind: str) -> dict[str, Any] | None:
    matching = [entry for entry in entries if entry.get("name") == name]
    if not matching:
        return None
    if len(matching) != 1 or matching[0].get("type") != kind or not matching[0].get("token"):
        raise ProvisionError(f"「{name}」有重名或类型不符，请在飞书确认后手动配置。")
    return matching[0]


def _folder(config: dict[str, Any], parent: str, entries: list[dict[str, Any]], name: str) -> dict[str, Any]:
    existing = _unique(entries, name, "folder")
    if existing:
        return existing
    data = _data(lark_json(config, [
        "drive", "+create-folder", "--as", "user", "--folder-token", parent, "--name", name,
    ], timeout=60))
    token = data.get("folder_token") or data.get("token") or data.get("file_token")
    if not token:
        raise ProvisionError(f"飞书未返回「{name}」的文件夹编号；未重复创建。")
    return {"token": str(token), "url": data.get("url", "")}


def provision(config: dict[str, Any], guide: Path) -> tuple[str, str]:
    """复用唯一同名文件夹；已存在的文件不覆盖；失败时交给向导提示。"""
    try:
        if not guide.is_file() or guide.name != GUIDE_NAME:
            raise ProvisionError("缺少本地使用说明；请使用完整源码包重试，或手动上传。")
        auth = lark_auth_status(config)
        if not auth.get("identities", {}).get("user", {}).get("available"):
            raise ProvisionError("尚未以用户身份授权飞书 CLI，请先完成浏览器授权。")
        # 显式读取本人根目录编号；不使用搜索，避免选中别人共享的同名文件夹。
        meta = _data(lark_json(config, [
            "api", "GET", "/open-apis/drive/explorer/v2/root_folder/meta", "--as", "user",
        ], timeout=30))
        root_token = str(meta.get("token") or "")
        if not root_token:
            raise ProvisionError("未取得本人飞书云盘根目录。")
        project = _folder(config, root_token, _list(config, root_token), ROOT_NAME)
        project_token = str(project["token"])
        entries = _list(config, project_token)
        # 在任何子目录写入前检查重名，防止误选或覆盖。
        for name in (INBOX_NAME, RESULTS_NAME):
            _unique(entries, name, "folder")
        guide_entry = _unique(entries, GUIDE_NAME, "file")
        inbox = _folder(config, project_token, entries, INBOX_NAME)
        results = _folder(config, project_token, entries, RESULTS_NAME)
        if not guide_entry:
            data = _data(lark_json(config, [
                "drive", "+upload", "--as", "user", "--folder-token", project_token,
                "--file", f"./{guide.name}",
            ], cwd=guide.parent, timeout=60))
            if not data.get("file_token"):
                raise ProvisionError("飞书未确认使用说明已上传；请先在云盘核对。")
        return str(inbox.get("url") or inbox["token"]), str(results.get("url") or results["token"])
    except (OSError, ValueError, subprocess.SubprocessError, RuntimeError) as exc:
        if isinstance(exc, ProvisionError):
            raise
        raise ProvisionError("飞书操作未能完成。请确认飞书 CLI 已更新、账号已授权且目录可编辑。") from None
