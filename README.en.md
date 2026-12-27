[简体中文](README.md) · **English**

# Shandian Transcribe

**Free local transcription with automatic Feishu/Lark archiving.**

Shandian Transcribe is an open-source recording workflow for macOS and Windows. Drop audio from a phone or computer into a Feishu/Lark Drive folder. The processing computer transcribes it locally, then saves the time-stamped transcript and optional notes to separate documents when Feishu/Lark output is configured.

[Install with an agent (recommended)](#quick-install) · [Manual setup](#manual-setup) · [Windows NVIDIA acceleration](docs/setup-windows.md#windows-nvidia-gpu) · [How to use](#how-to-use) · [Sample output](#sample-output) · [Project website](https://chenmozhe008.github.io/shandian-transcribe/)

![Shandian Transcribe product poster showing free local transcription and optional API or local AI notes](docs/assets/shandian-transcribe-poster.jpg)

[![CI](https://github.com/chenmozhe008/shandian-transcribe/actions/workflows/ci.yml/badge.svg)](https://github.com/chenmozhe008/shandian-transcribe/actions/workflows/ci.yml) [![License: MIT](https://img.shields.io/badge/License-MIT-green)](LICENSE)

## Features

- **Free local transcription.** FunASR / SenseVoice produces time-stamped text with numbered speakers in the primary pipeline. Only API-generated notes require a model API key.
- **One folder for every device.** Upload from iPhone, Android, or a computer. The background task checks the inbox every three minutes by default.
- **Three output modes.** Choose a transcript, a draft with local Ollama, or notes from DeepSeek or another compatible API. Ten templates cover meetings, interviews, courses, and other recording types. Custom Markdown prompts are supported.
- **Recovery by stage.** Files remain in the inbox while the processing computer is offline. The workflow can resume, reuse completed transcripts, and retry failed notifications.

Use it to review action items after a meeting, locate a quote from an interview, or find a lecture topic by chapter.

![Upload to the Feishu/Lark inbox, transcribe on a computer, and publish the transcript and optional notes](docs/assets/shandian-workflow.jpg)

## Quick install

You need macOS 13 or later, or 64-bit Windows 10/11, and a Feishu/Lark account with Drive access. Run setup on the computer that will transcribe your recordings.

### Install with a coding agent (recommended)

Copy this into Codex, Claude Code, WorkBuddy, or another agent with a local terminal:

```text
Install Shandian Transcribe on this computer: https://github.com/chenmozhe008/shandian-transcribe
Detect my OS and follow AGENTS.md and the platform guide. Start in Transcript only mode.
Tell me when to authorize Feishu/Lark. After authorization, use the setup wizard to prepare the inbox, results folder, and quick guide. Run a short test before enabling background processing. On Windows with a compatible NVIDIA GPU, set up GPU acceleration in a separate environment after the CPU test succeeds.
```

### Manual setup

[macOS installation](docs/setup-macos.md) · [Windows 10/11 installation](docs/setup-windows.md) · [Download the current source ZIP](https://github.com/chenmozhe008/shandian-transcribe/archive/refs/heads/master.zip)

The platform guides cover dependencies, authorization, and the setup wizard. They work with a Git clone or an extracted source ZIP. [Historical source releases](https://github.com/chenmozhe008/shandian-transcribe/releases)

On Windows, first verify one short recording with CPU transcription. If you have a compatible NVIDIA GPU, [enable acceleration](docs/setup-windows.md#windows-nvidia-gpu) in a separate environment and keep the CPU environment for fallback.

## How to use

Upload a recording to the inbox in Feishu/Lark Drive. Once processing completes, open the configured results folder or find the generated Markdown in `output/minutes/`.

[Upload from a phone or computer](docs/upload-from-phone.md) · [Troubleshooting](docs/troubleshooting.md)

## Sample output

[Sample meeting notes](examples/sample-minutes.md) · [Full transcript of the same example](examples/sample-transcript.txt)

![The transcript and corresponding meeting notes from the same sample](docs/assets/shandian-output-preview.jpg)

This illustrative sample shows the output format. Use notes to review the overview, chapters, decisions, and action items. Use the full transcript to find or verify a passage. With publishing and notifications enabled, Feishu/Lark delivers the document links in one message.

## Optional meeting notes

The default mode creates a transcript locally without a model API key. You can also add draft meeting notes with [Ollama on your computer](docs/setup-local-summary.md) or configure [API-generated notes](docs/setup-api.md). The API mode defaults to `deepseek-flash`, sends the transcript to your chosen provider, and is billed by usage. See the [local and API notes comparison](docs/summary-benchmark.md).

## Transcription benchmark

With models cached, the same 150-second Mandarin meeting sample took **48.8 seconds** with the current defaults on an Apple M2, and **21.8–22.7 seconds** with optional ONNX acceleration. Upload, queueing, notes, and publishing add to the total time. [Test setup and speaker accuracy](docs/local-transcription.md)

[FAQ](docs/faq.md) · [Changelog](CHANGELOG.md) · [Contributing](CONTRIBUTING.md) · [MIT License](LICENSE)
