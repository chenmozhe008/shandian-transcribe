#!/usr/bin/env python3
"""按出稿方式跳过纪要，或用本机 Ollama / 兼容 API 生成 Markdown。

- 只有 API 模式需要 Key，保存在项目根目录 .env；
- config.summary_enabled = false 时跳过纪要，只保留逐字稿；
- 输出直接要 Markdown 而不是 JSON——省去 schema 校验，读者好改提示词。
"""

from __future__ import annotations

import json
import os
import re
import ssl
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

from common import atomic_write_json, log, resolve_path, update_status
from glossary import apply_replacements, glossary_prompt_block, load_glossary
from local_summary import local_model, summarize_locally, summary_mode
from metrics import mark_stage_started, record_stage_finished

PROMPT_TEMPLATE = """你是中文会议纪要助手，请严格对标飞书妙记「智能纪要」的风格，但保持开源版轻量、可读。
只能根据输入内容总结，不要编造人物、日期、金额、链接、待办。以下标为可选的章节没有内容就整节略过，不要写「无」。

{speaker_policy}

本次文稿类型要求：
{template_instructions}

请输出 Markdown，结构必须如下：

# {{一句话内容标题}}

## 总结
直接交代讨论主题和关键结果，不用固定套话。

## 主题大纲
- **一级主题**
  - **子主题**：说明这一组内容。
    - 具体事实。保留原文里的数字、人名、机构、时间、专有名词和做法。
- **后续工作计划**
  - 只列录音结束后仍需要继续推进的事情；没有就省略这一项。

## 待办
- [ ] 只列明确行动项，尽量写清负责人/对象/完成标准。
- 可选；没有明确行动项就省略。没有明确负责人或期限时，不猜测。

## 智能章节
可选；只有原稿有时间戳时才写。使用原稿中已有的时间点，不编造时间或跳转链接。不为短录音硬凑数量。每章格式：
### [00:00:00] 章节标题
本章节用 2-4 句自然语言说明讨论了什么、结论是什么。

## 关键决策
可选；只有明确决策才写。有则按：
- **决策**：
- **背景问题**：
- **讨论方案**：
- **决策依据**：

## 金句时刻
可选；原稿有值得保留的表述才写，用引用块逐字引用，不润色，不拼接。

写作规则：
1. 标题是 8-20 字名词短语，必须从内容归纳，不要照抄「录音-时间」「测试录音」这类默认文件名，不要带日期。
2. 待办只收录录音结束后仍未完成、且原文有明确证据的行动；不要推断「添加微信、拉群、发资料」等原文没说的动作。
3. 对明显转写错误要按上下文纠正，例如 AIGC、DeepSeek、飞书、FunASR、SenseVoice、GitHub 等专名。
4. 单人录音不要写「说话人1」。多人讨论的摘要、大纲、待办和决策也不要使用机械编号；只有「智能章节」需要区分观点时才保留「说话人1/说话人2」。
5. 中文为主，夹杂英文术语时保留英文；标点用中文符号。

原始文件名/标题：{title}
{glossary_block}
逐字稿：
{transcript}
"""


def system_ssl_context() -> ssl.SSLContext:
    """优先使用系统证书库，兼容公司网络的受信任代理证书；绝不关闭 TLS 校验。"""
    try:
        import truststore  # type: ignore

        return truststore.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    except ImportError:
        return ssl.create_default_context()


def speaker_policy_text(transcript: str) -> str:
    speakers = set(re.findall(r"(?:说话人|speaker_)\s*([0-9]+)", transcript))
    if len(speakers) <= 1:
        return (
            "这是一段单人或近似单人录音。纪要、章节、待办里不要写「说话人1」"
            "或「speaker_1」，直接用自然叙述。"
        )
    return (
        "这是一段多人讨论。摘要、大纲、待办和决策不要写「说话人1/2」这类机械编号，"
        "有真实身份就用真实身份，否则用客观陈述；只有「智能章节」需要区分观点时"
        "才可以保留「说话人1」「说话人2」。不要出现 speaker_1 这类英文标签。"
    )


def template_instructions(config: dict[str, Any] | None = None) -> str:
    config = config or {}
    custom = str(config.get("summary_prompt_file") or "").strip()
    if custom:
        path = resolve_path(custom)
        if not path.is_file():
            raise RuntimeError(f"自定义提示词文件不存在：{path}")
    else:
        template = str(config.get("summary_template") or "meeting")
        path = resolve_path(f"prompts/{template}.md")
        if not path.is_file():
            raise RuntimeError(f"未知纪要模板：{template}")
    return path.read_text(encoding="utf-8").strip()


def build_prompt(
    manifest: dict[str, Any],
    transcript: str,
    config: dict[str, Any] | None = None,
) -> str:
    glossary = load_glossary(config)
    return PROMPT_TEMPLATE.format(
        title=str(manifest.get("title", "录音纪要")),
        transcript=transcript,
        speaker_policy=speaker_policy_text(transcript),
        template_instructions=template_instructions(config),
        glossary_block=glossary_prompt_block(glossary),
    )


def speaker_ids_in_text(text: str) -> set[str]:
    return set(re.findall(r"(?:说话人|发言人|speaker_)\s*([0-9]+)", text, re.IGNORECASE))


def suppress_single_speaker_labels(text: str, transcript: str) -> str:
    """Prompt 之外再兜底一次，避免单人录音偶发出现无意义编号。"""
    if len(speaker_ids_in_text(transcript)) > 1:
        return text
    return re.sub(
        r"(?:说话人|发言人|speaker_)\s*1\s*[：:]?\s*",
        "",
        text,
        flags=re.IGNORECASE,
    )


_SPEAKER_NUMBER = re.compile(r"(?:说话人|发言人)\s*(\d+)|speaker_(\d+)", re.IGNORECASE)
_PROTECTED_SPEAKER_SECTIONS = {
    "智能章节",
    "金句时刻",
    "完整文字稿",
    "文字稿",
    "文字记录",
}


def neutralize_summary_speaker_numbers(markdown: str) -> str:
    """自然化总结区的说话人编号，同时保留章节叙述和原话证据。"""
    lines = markdown.splitlines(keepends=True)
    target_indexes: list[int] = []
    section = ""
    in_code_fence = False
    for index, line in enumerate(lines):
        stripped = line.strip()
        if stripped.startswith("```"):
            in_code_fence = not in_code_fence
            continue
        heading = re.match(r"^##\s+(.+?)\s*$", stripped)
        if heading:
            section = heading.group(1).strip()
        if not in_code_fence and section not in _PROTECTED_SPEAKER_SECTIONS:
            target_indexes.append(index)

    ordered: list[str] = []
    for index in target_indexes:
        for match in _SPEAKER_NUMBER.finditer(lines[index]):
            number = match.group(1) or match.group(2)
            if number not in ordered:
                ordered.append(number)
    if not ordered:
        return markdown

    if len(ordered) == 1:
        aliases = {ordered[0]: "有发言人"}
    else:
        labels = ["一方", "另一方", "第三位发言人", "第四位发言人", "第五位发言人"]
        aliases = {
            number: (labels[index] if index < len(labels) else f"第{index + 1}位发言人")
            for index, number in enumerate(ordered)
        }

    def replace(match: re.Match[str]) -> str:
        number = match.group(1) or match.group(2)
        return aliases.get(number, match.group(0))

    duplicate_suffix = re.compile(
        r"(一方|另一方|第[一二三四五六七八九十\d]+位发言人|有发言人)方"
    )
    for index in target_indexes:
        lines[index] = _SPEAKER_NUMBER.sub(replace, lines[index])
        lines[index] = duplicate_suffix.sub(r"\1", lines[index])
    return "".join(lines)


def clean_generated_title(raw: str, fallback: str) -> str:
    title = raw.strip().strip("#").strip()
    title = re.sub(r"^(智能纪要|会议纪要|录音纪要|标题)\s*[：:]\s*", "", title).strip()
    title = re.sub(r"^\d{4}[-/.年]?\d{1,2}[-/.月]?\d{1,2}[日]?\s*", "", title).strip()
    title = re.sub(r"^录音[-_\s]*\d{4,}[-_\s]*\d{2,4}\s*", "", title).strip()
    if not title or len(title) < 4:
        return fallback
    return title[:30]


def extract_generated_title(markdown: str, fallback: str) -> str:
    for line in markdown.splitlines():
        stripped = line.strip()
        if stripped.startswith("# "):
            return clean_generated_title(stripped[2:], fallback)
        if stripped.startswith("标题：") or stripped.startswith("建议标题："):
            return clean_generated_title(stripped.split("：", 1)[1], fallback)
    return fallback


def ensure_h1(markdown: str, title: str) -> str:
    stripped = markdown.lstrip()
    if stripped.startswith("# "):
        return stripped
    return f"# {title}\n\n{stripped}"


_OPTIONAL_MINUTES_SECTIONS = {"待办", "智能章节", "关键决策", "金句时刻"}
_EMPTY_SECTION_LINE = re.compile(
    r"^(?:[-*+]\s+)?(?:\[[ xX]\]\s+)?(?:无|暂无|无明确待办|无明确决策|"
    r"无明确行动项|不适用)[。.!！]?$"
)


def omit_empty_summary_sections(markdown: str) -> str:
    """Strip only empty known sections; leave custom headings/content intact."""
    lines = markdown.splitlines(keepends=True)
    sections: list[tuple[int, str]] = []
    in_fence = False
    for i, line in enumerate(lines):
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
        if not in_fence:
            heading = re.match(r"^##[ \t]+(.+?)\s*$", line)
            if heading:
                sections.append((i, heading[1]))
    end = len(lines)
    for start, name in reversed(sections):
        if name in _OPTIONAL_MINUTES_SECTIONS:
            body = (line.strip() for line in lines[start + 1:end])
            if all(not line or _EMPTY_SECTION_LINE.fullmatch(line) for line in body):
                del lines[start:end]
        end = start
    return "".join(lines).rstrip() + "\n"


class SummaryTruncatedError(RuntimeError):
    """The provider ran out of output budget before completing the notes."""


def call_llm(prompt: str, config: dict[str, Any]) -> str:
    key_env = str(config.get("summary_api_key_env") or "DEEPSEEK_API_KEY")
    api_key = os.environ.get(key_env, "").strip()
    if not api_key:
        raise RuntimeError(f"缺少 {key_env}（写在项目根目录 .env 里）")
    base_url = str(config.get("summary_api_base", "https://api.deepseek.com")).rstrip("/")
    model = str(config.get("summary_model", "deepseek-flash"))
    max_tokens = int(config.get("summary_max_tokens", 16000))
    body: dict[str, object] = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": max_tokens,
        "stream": False,
    }
    if model.lower().startswith("deepseek"):
        thinking_type = str(config.get("summary_thinking", "enabled"))
        body["thinking"] = {"type": thinking_type}
        if thinking_type != "disabled":
            body["reasoning_effort"] = str(config.get("summary_reasoning_effort", "low"))
    request = urllib.request.Request(
        f"{base_url}/chat/completions",
        data=json.dumps(body).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
        method="POST",
    )
    last_error: Exception | None = None
    for _attempt in range(2):  # 网络抖动重试一次；4xx 直接抛
        try:
            with urllib.request.urlopen(
                request,
                timeout=600,
                context=system_ssl_context(),
            ) as response:
                payload = json.loads(response.read().decode("utf-8"))
            choice = payload["choices"][0]
            if choice.get("finish_reason") == "length":
                raise SummaryTruncatedError(
                    f"API 纪要未写完（输出上限 {max_tokens} token 或超过上下文限制）。"
                    "请调整 summary_max_tokens 或缩短录音后手动重试。"
                )
            content = str(choice["message"].get("content") or "").strip()
            if content:
                return content
            last_error = RuntimeError("模型返回空内容")
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", "replace")[:300]
            if exc.code in {401, 403}:
                raise RuntimeError(f"模型 API Key 无效或没有权限（{exc.code}）：{detail}") from exc
            if exc.code in {402, 429}:
                raise RuntimeError(f"模型余额不足或请求受限（{exc.code}）：{detail}") from exc
            if 400 <= exc.code < 500:
                raise RuntimeError(f"模型请求配置有误（{exc.code}）：{detail}") from exc
            last_error = RuntimeError(f"模型接口返回 {exc.code}：{detail}")
        except (urllib.error.URLError, TimeoutError, ConnectionError, json.JSONDecodeError, KeyError) as exc:
            last_error = exc
    raise RuntimeError(f"纪要生成失败：{last_error}")


def generate_minutes(task_dir: Path, config: dict[str, Any]) -> bool:
    manifest = json.loads((task_dir / "manifest.json").read_text(encoding="utf-8"))
    raw_transcript = (task_dir / "transcript.txt").read_text(encoding="utf-8")
    transcript, _ = apply_replacements(raw_transcript, load_glossary(config))

    mode = summary_mode(config)
    key_env = str(config.get("summary_api_key_env") or "DEEPSEEK_API_KEY")
    missing_key = mode == "api" and not os.environ.get(key_env, "").strip()
    if mode == "transcript" or missing_key:
        message = f"未配置 {key_env}，仅发布文字稿。" if missing_key else "文字稿已就绪。"
        update_status(task_dir, "minutes_ready", message, summary_skipped=True, retryable=True, error=None)
        return True

    update_status(task_dir, "summarizing", "正在生成智能纪要。")
    mark_stage_started(task_dir, "summary")
    try:
        prompt = build_prompt(manifest, transcript, config)
        if mode == "ollama":
            summary = summarize_locally(prompt, config)
        elif mode == "api":
            summary = call_llm(prompt, config)
        else:
            raise RuntimeError(f"未知纪要模式：{mode}。请重新运行配置向导。")
    except SummaryTruncatedError as exc:
        update_status(task_dir, "minutes_failed", str(exc), error=str(exc), retryable=False)
        return False
    except Exception as exc:
        update_status(task_dir, "minutes_failed", str(exc)[:300], error=str(exc)[:800])
        return False

    fallback_title = str(manifest.get("title") or "录音纪要")
    generated_title = extract_generated_title(summary, fallback_title)
    if generated_title and generated_title != manifest.get("title"):
        manifest = {**manifest, "original_title": manifest.get("original_title") or manifest.get("title"), "title": generated_title}
        atomic_write_json(task_dir / "manifest.json", manifest)
    summary = ensure_h1(summary, generated_title)
    summary = suppress_single_speaker_labels(summary, transcript)
    summary = omit_empty_summary_sections(neutralize_summary_speaker_numbers(summary))
    if mode == "ollama":
        heading, _, body = summary.partition("\n")
        summary = (
            f"{heading}\n\n> 本地 AI 生成的纪要草稿。请对照文字稿核对待办、负责人和决策。"
            f"\n\n{body.lstrip()}\n"
        )
    # 文字稿由发布阶段单独生成、单独导入飞书；纪要文件只承载可快速阅读的内容。
    (task_dir / "minutes.md").write_text(summary, encoding="utf-8")
    update_status(task_dir, "minutes_ready", "智能纪要已生成。", display_title=generated_title,
                  summary_skipped=False, retryable=True, error=None)
    model = local_model(config) if mode == "ollama" else str(config.get("summary_model", "deepseek-flash"))
    record_stage_finished(task_dir, config, "summary", backend=model)
    return True


if __name__ == "__main__":
    import sys

    from common import load_config, resolve_path

    if len(sys.argv) != 2:
        raise SystemExit("用法：python3 scripts/minutes.py <任务包目录>")
    ok = generate_minutes(resolve_path(sys.argv[1]), load_config())
    log("纪要完成" if ok else "纪要失败")
    raise SystemExit(0 if ok else 1)
