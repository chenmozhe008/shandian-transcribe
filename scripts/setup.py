#!/usr/bin/env python3
"""交互式配置向导：配置本机；经确认可在本人飞书云盘创建目录，不上传密钥。"""

from __future__ import annotations

import getpass
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

from common import (
    atomic_write_json,
    current_user_open_id,
    configured_folder,
    folder_token_from,
    load_dotenv,
)
from local_summary import DEFAULT_MODEL, check_local_model, local_model, summary_mode
from provision_feishu import GUIDE_NAME, ROOT_NAME, ProvisionError, provision

ROOT = Path(__file__).resolve().parents[1]
MODES = {"1": "transcript", "2": "ollama", "3": "api"}
MODELSCOPE_OLLAMA_MODEL = "modelscope.cn/Qwen/Qwen3-4B-GGUF"


def _usable(value: Any) -> str:
    text = str(value or "").strip()
    return text if text.isascii() else ""


def _ask(label: str, default: str = "", *, required: bool = False) -> str:
    suffix = f" [{default}]" if default else ""
    while True:
        value = input(f"{label}{suffix}：").strip() or default
        if value or not required:
            return value
        print("这一项不能为空。")


def _ask_yes_no(label: str, default: bool = True) -> bool:
    hint = "Y/n" if default else "y/N"
    raw = input(f"{label} [{hint}]：").strip().lower()
    if not raw:
        return default
    return raw in {"y", "yes", "1", "true", "是"}


def _read_json(path: Path) -> dict[str, Any]:
    if not path.is_file():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise SystemExit(f"{path.name} 不是合法 JSON：{exc}") from exc


def merged_config(existing: dict[str, Any]) -> dict[str, Any]:
    template = _read_json(ROOT / "config.example.json")
    executable_defaults = dict(template.get("executables", {}))
    if os.name == "nt":
        executable_defaults.update({
            "lark_cli": "lark-cli.cmd",
            "ffmpeg": "",
            "ffprobe": "",
            "funasr_python": "asr-venv\\Scripts\\python.exe",
        })
    executables = {**executable_defaults, **existing.get("executables", {})}
    return {**template, **existing, "executables": executables}


def persist_executable_paths(config: dict[str, Any]) -> None:
    """后台任务的 PATH 可能不同；记录向导当前找到的 CLI 和 Node.js。"""
    executables = config.setdefault("executables", {})
    defaults = {
        "lark_cli": "lark-cli.cmd" if os.name == "nt" else "lark-cli",
        "node": "node.exe" if os.name == "nt" else "node",
    }
    for key, fallback in defaults.items():
        configured = str(executables.get(key) or "").strip()
        if "/" in configured or "\\" in configured:
            continue
        detected = shutil.which(configured or fallback)
        if detected:
            executables[key] = os.path.abspath(detected)


def write_env_key(key: str, env_name: str = "DEEPSEEK_API_KEY") -> None:
    if not key:
        return
    path = ROOT / ".env"
    lines = path.read_text(encoding="utf-8").splitlines() if path.is_file() else []
    prefix = f"{env_name}="
    replaced = False
    output: list[str] = []
    for line in lines:
        if line.strip().startswith(prefix):
            output.append(prefix + key)
            replaced = True
        else:
            output.append(line)
    if not replaced:
        output.append(prefix + key)
    path.write_text("\n".join(output).rstrip() + "\n", encoding="utf-8")
    if os.name != "nt":
        path.chmod(0o600)


def prepare_local_model(config: dict[str, Any]) -> None:
    """Detect local Ollama and optionally pull the open-source model with a fast CN mirror."""
    model = local_model(config)
    config["ollama_model"] = model
    try:
        ready = check_local_model(config)
    except RuntimeError:
        ready = ""
    if ready:
        print(f"✅ 已检测到本机 Ollama 模型：{ready}。")
        return

    ollama_bin = shutil.which("ollama")
    if not ollama_bin:
        print(f"本地纪要默认模型：{model}（约 2.5 GB）。未检测到 Ollama，请先安装并打开 Ollama：")
        print("  官网下载：https://ollama.com/download")
        if os.name == "nt":
            print("  Windows 快捷安装：winget install Ollama.Ollama")
        else:
            print("  macOS 快捷安装：brew install --cask ollama")
        print("安装后运行以下任一条下载模型（国内推荐第一条魔搭加速源）：")
        print(f"  1. 国内加速：ollama pull {MODELSCOPE_OLLAMA_MODEL}")
        print(f"  2. 官方源：  ollama pull {DEFAULT_MODEL}")
        print("（若选魔搭加速源，把 config.json 的 ollama_model 改为对应名称即可，或重跑本向导自动配置。）")
        print("说明见 docs/setup-local-summary.md。")
        return

    print("检测到已安装 Ollama，但当前模型尚未下载。")
    if not _ask_yes_no("现在自动下载开源纪要模型（约 2.5 GB）", True):
        print(f"可稍后手动下载：ollama pull {MODELSCOPE_OLLAMA_MODEL} 或 ollama pull {model}")
        return

    target_model = model
    if model in {DEFAULT_MODEL, MODELSCOPE_OLLAMA_MODEL}:
        print("选择模型下载源：")
        print(f"  1. 国内加速源（ModelScope 魔搭：{MODELSCOPE_OLLAMA_MODEL}，国内网络推荐）")
        print(f"  2. Ollama 官方源（{DEFAULT_MODEL}）")
        source_default = "1" if model == MODELSCOPE_OLLAMA_MODEL or model == DEFAULT_MODEL else "2"
        while (source := _ask("下载源", source_default)) not in {"1", "2"}:
            print("请输入 1 或 2。")
        target_model = MODELSCOPE_OLLAMA_MODEL if source == "1" else DEFAULT_MODEL
        config["ollama_model"] = target_model

    print(f"正在下载 {target_model}，请保持 Ollama 处于运行状态...")
    try:
        result = subprocess.run([ollama_bin, "pull", target_model])
    except OSError as exc:
        print(f"⚠️ 启动 ollama pull 失败：{exc}。请先打开 Ollama 后手动下载。")
        return
    if result.returncode == 0:
        print(f"✅ 模型已下载：{target_model}。")
    else:
        print("⚠️ 模型下载未完成。请确认 Ollama 服务已打开，或稍后手动运行：")
        print(f"   ollama pull {target_model}")


def configure_summary(config: dict[str, Any], current_mode: str) -> None:
    print("\n选择出稿方式，之后随时可以重新运行向导切换：")
    print("  1. 只转写（最快跑通，无需 API Key）")
    print("  2. 本地 AI 纪要（开源模型，免 API Key、不花钱；适合 30 分钟以内日常会议草稿）")
    print("  3. API 智能纪要（DeepSeek 等，几分钱/篇、速度快质量稳；1 小时以上长录音更推荐）")
    default = next((number for number, mode in MODES.items() if mode == current_mode), "1")
    while (choice := _ask("出稿方式", default)) not in MODES:
        print("请输入 1、2 或 3。")
    mode = MODES[choice]
    config["summary_enabled"] = mode != "transcript"
    if mode == "transcript":
        return
    config["summary_provider"] = mode
    if mode == "ollama":
        prepare_local_model(config)
        return

    key_env = str(config.get("summary_api_key_env") or "DEEPSEEK_API_KEY")
    print(f"纪要模型：{config.get('summary_model') or 'deepseek-flash'}。其他 API 和纪要模板可稍后配置。")
    load_dotenv()
    if not os.environ.get(key_env):
        if os.name == "nt":
            print("提示：Windows 终端如无法用 Ctrl+V 粘贴密钥，可直接回车跳过，稍后用记事本编辑 .env。")
        key = getpass.getpass(f"模型 API Key（写入 {key_env}，可留空）：").strip()
        if any(not char.isprintable() for char in key):
            print("没有保存密钥：输入含控制字符。在 Windows 可用本机编辑器填写 .env。")
            return
        write_env_key(key, key_env)


def configure_feishu(config: dict[str, Any], existing: dict[str, Any]) -> None:
    if not any(configured_folder(existing, kind) for kind in ("inbox", "output")):
        print(f"可在本人飞书云盘准备「{ROOT_NAME}」：录音收件箱、录音结果和使用说明。")
        if _ask_yes_no("使用已授权的账号自动准备这三个项目"):
            try:
                inbox, output = provision(config, ROOT / GUIDE_NAME)
            except ProvisionError as exc:
                print(f"自动准备未完成：{exc}")
                print("已创建的项目不删除，也不覆盖同名内容。核对后可重新运行向导，或继续手动填链接。")
                if not _ask_yes_no("现在改用手动配置", False):
                    raise SystemExit(1) from None
            else:
                config["feishu_inbox_folder_link"] = inbox
                config["feishu_output_folder_link"] = output
                print(f"飞书已确认「{ROOT_NAME}」下有收件箱、结果文件夹和使用说明。")
                return

    inbox_default = _usable(config.get("feishu_inbox_folder_link")) or configured_folder(existing, "inbox")
    while True:
        inbox = _ask("飞书“录音收件箱”文件夹链接", inbox_default, required=True)
        if folder_token_from(inbox):
            break
        print("链接无效，请粘贴浏览器地址栏中含 /drive/folder/ 的整条链接。")
    config["feishu_inbox_folder_link"] = inbox

    output_default = _usable(config.get("feishu_output_folder_link")) or configured_folder(existing, "output")
    while True:
        output = _ask("飞书“录音结果”文件夹链接（输入 - 只保存到电脑）", output_default)
        if not output or output == "-" or folder_token_from(output):
            break
        print("请粘贴飞书文件夹完整链接，或输入 -。")
    config["feishu_output_folder_link"] = "" if output == "-" else output
    if output == "-":
        config.pop("feishu_output_folder_token", None)


def main() -> int:
    print("\n闪电录音转写 · 配置向导")
    print("密钥只写入本机 .env，不会显示或提交到 GitHub。\n")

    config_path = ROOT / "config.json"
    existing = _read_json(config_path)
    config = merged_config(existing)
    persist_executable_paths(config)

    configure_feishu(config, existing)

    configure_summary(config, summary_mode(existing) if existing else "transcript")

    prior_notify = str(config.get("feishu_notify_mode") or "direct").lower()
    if prior_notify == "webhook":
        config["feishu_notify_mode"] = "webhook" if _ask_yes_no("保留现有飞书群通知") else "off"
    else:
        notify_direct = _ask_yes_no("处理完成后直接发飞书消息给自己", prior_notify == "direct")
        config["feishu_notify_mode"] = "direct" if notify_direct else "off"
    if config["feishu_notify_mode"] == "direct":
        detected = current_user_open_id(config)
        if detected:
            print("✅ 已自动识别当前飞书账号。")
        else:
            print(
                "⚠️ 尚未识别飞书账号。保存后运行：\n"
                "   lark-cli auth login --domain drive,docs --scope \"im:message.send_as_user im:message\""
            )

    atomic_write_json(config_path, config)
    print(f"\n✅ 配置已保存：{config_path}")
    print("下一步运行环境自检：python scripts/setup_check.py\n")

    if _ask_yes_no("现在运行环境自检", True):
        return subprocess.run([sys.executable, str(ROOT / "scripts" / "setup_check.py")]).returncode
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
