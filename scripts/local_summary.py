"""Ollama integration for summaries that stay on the processing computer."""

from __future__ import annotations

import http.client
import json
from typing import Any

DEFAULT_MODEL = "qwen3:4b-instruct"


def summary_mode(config: dict[str, Any]) -> str:
    if not config.get("summary_enabled", True):
        return "transcript"
    return str(config.get("summary_provider") or "api")


def local_model(config: dict[str, Any]) -> str:
    return str(config.get("ollama_model") or DEFAULT_MODEL).strip()


def _request(
    config: dict[str, Any], path: str, *, data: dict | None = None, timeout: int = 5,
) -> dict:
    # Direct loopback connection: no proxy, redirect, cloud URL or API credentials.
    port = int(config.get("ollama_port", 11434))
    if not 1 <= port <= 65535:
        raise ValueError("ollama_port 应为 1–65535。")
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=timeout)
    try:
        if data is None:
            connection.request("GET", path)
        else:
            connection.request("POST", path, json.dumps(data), {"Content-Type": "application/json"})
        response = connection.getresponse()
        if response.status != 200:
            raise RuntimeError(f"本机 Ollama 请求失败（HTTP {response.status}）。请检查服务、模型和上下文长度。")
        payload = json.loads(response.read())
        if not isinstance(payload, dict):
            raise ValueError("unexpected Ollama response")
        return payload
    except (OSError, ValueError, http.client.HTTPException) as exc:
        raise RuntimeError("无法连接本机 Ollama 或模型响应异常，请打开 Ollama 后重试。") from exc
    finally:
        connection.close()


def check_local_model(config: dict[str, Any]) -> str:
    model = local_model(config)
    tag = model if ":" in model.rsplit("/", 1)[-1] else f"{model}:latest"
    if tag.endswith("-cloud") or tag.endswith(":cloud"):
        raise RuntimeError("请选择 Ollama 本地模型，例如 qwen3:4b-instruct。")
    for entry in _request(config, "/api/tags").get("models", []):
        if tag in (entry.get("name"), entry.get("model")):
            if entry.get("size", 0) > 0 and not (entry.get("remote_host") or entry.get("remote_model")):
                return tag
            break
    raise RuntimeError(f"Ollama 中没有已下载的本地模型 {tag}。请先下载模型后重试。")


def summarize_locally(prompt: str, config: dict[str, Any]) -> str:
    model = check_local_model(config)
    context = 8192 if len(prompt) <= 5000 else 32768
    prompt += (
        "\n\n只输出一份简洁的最终纪要。请严格区分建议和已达成的决策："
        "例如「建议」「可以考虑」「可不可以」以及询问或反馈，都只记录在大纲或章节；"
        "只有原文明示已经决定或达成一致，才写入关键决策。"
        "待办必须有明确承诺或任务指派，不能从建议、问题或缺货情况推导出待办。"
        "没有相应原话依据的栏目写「无」。"
    )
    payload = _request(config, "/api/chat", timeout=1800, data={
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "stream": False,
        "truncate": False,
        "shift": False,
        "options": {"num_ctx": context, "num_predict": 3072, "temperature": 0.2, "repeat_penalty": 1.1},
    })
    content = str(payload.get("message", {}).get("content") or "").strip()
    if not content or payload.get("done_reason") == "length":
        raise RuntimeError("本地模型未输出完整纪要。请检查上下文，或将录音分段后重试。")
    return content
