#!/usr/bin/env python3
"""轻量术语表：确定性硬替换 + 纪要词锚，零额外依赖。

- 仅在配置了 glossary_file（且文件存在）时生效；未配置时完全无副作用。
- 原始 transcript.txt / transcript.json 保持不变，仅在生成纪要和导出文字稿时应用替换。
"""

from __future__ import annotations

import json
import re
from typing import Any

from common import resolve_path


def load_glossary(config: dict[str, Any] | None) -> dict[str, Any]:
    if not isinstance(config, dict):
        return {}
    raw_path = str(config.get("glossary_file") or "").strip()
    if not raw_path:
        return {}
    path = resolve_path(raw_path)
    if not path.is_file():
        return {}
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    return payload if isinstance(payload, dict) else {}


def apply_replacements(
    text: str,
    glossary: dict[str, Any] | None,
) -> tuple[str, list[dict[str, Any]]]:
    """Apply deterministic longest-first replacements without touching raw files."""
    if not text or not isinstance(glossary, dict):
        return text, []
    replacements = glossary.get("replacements")
    if not isinstance(replacements, dict) or not replacements:
        return text, []

    pairs = [
        (str(src).strip(), str(dst).strip())
        for src, dst in replacements.items()
        if str(src).strip() and str(dst).strip() and str(src).strip() != str(dst).strip()
    ]
    # Replace longer phrases first to avoid partial overlap conflicts.
    pairs.sort(key=lambda item: len(item[0]), reverse=True)

    updated = text
    applied: list[dict[str, Any]] = []
    for src, dst in pairs:
        updated, count = re.subn(re.escape(src), dst, updated)
        if count:
            applied.append({"original": src, "corrected": dst, "count": count})
    return updated, applied


def preferred_terms(glossary: dict[str, Any] | None) -> list[str]:
    if not isinstance(glossary, dict):
        return []
    raw = glossary.get("preferred_terms")
    if not isinstance(raw, list):
        return []
    seen: set[str] = set()
    terms: list[str] = []
    for item in raw:
        term = str(item).strip()
        if not term:
            continue
        key = term.casefold()
        if key in seen:
            continue
        seen.add(key)
        terms.append(term)
    return terms


def glossary_prompt_block(glossary: dict[str, Any] | None) -> str:
    terms = preferred_terms(glossary)
    if not terms:
        return ""
    return (
        "\n用户术语表（逐字稿里若出现这些词的同音错字，优先按下列准确写法纠正，但不要编造原文未提及的词）：\n"
        + "、".join(terms)
        + "\n"
    )
