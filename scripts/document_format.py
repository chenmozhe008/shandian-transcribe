"""Portable layout for the local Markdown and Feishu transcript."""
from __future__ import annotations

import re

_TIMESTAMP = re.compile(r"^\s*\[([0-9]{2,}:[0-5][0-9]:[0-5][0-9]|[0-9]+:[0-5][0-9])\][ \t]*(.*)$")
_SPEAKER = re.compile(r"^(?:说话人\s*|speaker_)([0-9]+)[ \t]*[：:][ \t]*", re.I)


def _markdown_text(value: str) -> str:
    """Escape markup without changing what the reader sees."""
    return re.sub(r"([\\`*_{}\[\]()<>#+.!|~-])", r"\\\1", value)


def render_transcript_markdown(title: str, transcript: str, *, day: str = "") -> str:
    """Keep every timestamp and source utterance, using plain, portable blocks.

    Use the same (optionally glossary-corrected) transcript that generated
    the notes. Don't assume speakers when only a single label was detected
    or infer timing for older, unlabelled input.
    """
    title = _markdown_text(" ".join(title.splitlines()))
    lines = [f"# {day + ' ' if day else ''}完整文字稿：{title}", ""]
    entries: list[tuple[str, str, str]] = []
    for raw in transcript.splitlines():
        match = _TIMESTAMP.match(raw)
        if not match:
            entries.append(("", "", raw))
            continue
        timestamp, body = match.groups()
        speaker_match = _SPEAKER.match(body)
        speaker = speaker_match[1] if speaker_match else ""
        if speaker_match:
            body = body[speaker_match.end():]
        entries.append((timestamp, speaker, body))

    show_speakers = len({speaker for _, speaker, _ in entries if speaker}) > 1
    previous_speaker = ""
    for timestamp, speaker, value in entries:
        if timestamp:
            lines.append("")
            label = f"**说话人 {speaker}**　" if show_speakers and speaker and speaker != previous_speaker else ""
            lines += [f"{label}{timestamp}", ""]
        if value:
            lines.append(_markdown_text(value))
        elif not timestamp:
            lines.append("")
        previous_speaker = speaker if timestamp else previous_speaker
    return "\n".join(lines).rstrip() + "\n"
