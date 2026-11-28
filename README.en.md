[简体中文](README.md) · **English**

# Shandian Transcribe

**Free local transcription with automatic Feishu/Lark archiving.**

Shandian Transcribe is an open-source recording workflow for macOS and Windows. Drop audio from a phone or computer into a Feishu/Lark Drive folder. The processing computer transcribes it locally, then saves the time-stamped transcript and optional notes to separate documents when Feishu/Lark output is configured.

[Install with an agent (recommended)](#quick-install) · [Manual setup](#manual-setup) · [Process your first recording](#process-your-first-recording) · [Sample output](#sample-output) · [Project website](https://chenmozhe008.github.io/shandian-transcribe/)

![Shandian Transcribe product poster showing free local transcription and optional API or local AI notes](docs/assets/shandian-transcribe-poster.jpg)

[![CI](https://github.com/chenmozhe008/shandian-transcribe/actions/workflows/ci.yml/badge.svg)](https://github.com/chenmozhe008/shandian-transcribe/actions/workflows/ci.yml) [![License: MIT](https://img.shields.io/badge/License-MIT-green)](LICENSE)

## Sample output

[Sample meeting notes](examples/sample-minutes.md) · [Full transcript of the same example](examples/sample-transcript.txt)

![The transcript and corresponding meeting notes from the same sample](docs/assets/shandian-output-preview.jpg)

This illustrative sample shows the output format. Use notes to review the overview, chapters, decisions, and action items. Use the full transcript to find or verify a passage. With publishing and notifications enabled, Feishu/Lark delivers the document links in one message.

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

Copy this into Codex, Claude Code, Cursor, or another agent with a local terminal:

```text
Install Shandian Transcribe on this computer: https://github.com/chenmozhe008/shandian-transcribe
Detect my OS and follow AGENTS.md and the platform guide. Start in Transcript only mode.
Tell me when and where to authorize Feishu/Lark, provide the folder links, and upload a test recording.
Once we confirm I can open the first transcript, set up background processing and show me where to upload and find results.
```

### Manual setup

[macOS installation](docs/setup-macos.md) · [Windows 10/11 installation](docs/setup-windows.md) · [Download the current source ZIP](https://github.com/chenmozhe008/shandian-transcribe/archive/refs/heads/master.zip)

The platform guides cover dependencies, authorization, and the setup wizard. They work with a Git clone or an extracted source ZIP. [Historical source releases](https://github.com/chenmozhe008/shandian-transcribe/releases)

## Process your first recording

1. In the wizard choose **Transcript only** and enter your Feishu/Lark inbox link. Enter the results folder link for Feishu/Lark output or type `-` for local files only.
2. Upload a clear 30–60 second recording to the inbox and wait until it appears in Feishu/Lark Drive.
3. Ask the agent to run the checks and process it once. For manual setup, use the [platform commands and walkthrough](docs/first-recording.md). The first run may download speech models.
4. Open the transcript in `output/minutes/` or in the configured Feishu/Lark results folder. Once you can read the text and timestamps, enable the background task.

## Output modes

| Mode | Output | Requirements |
| --- | --- | --- |
| **Transcript only** (installation default) | Time-stamped transcript | No model API key |
| **Local AI notes** | Transcript and draft notes | [Ollama and a local model](docs/setup-local-summary.md) |
| **API notes** | Transcript and meeting notes | [`deepseek-flash` by default, or another compatible model](docs/setup-api.md), billed according to the provider |

Existing Git installations can update with `git pull --ff-only` from the project directory.

## Daily use

Upload a recording to the inbox in Feishu/Lark Drive. Once processing completes, open the configured results folder or find the generated Markdown in `output/minutes/`.

[Upload from a phone or computer](docs/upload-from-phone.md) · [Troubleshooting](docs/troubleshooting.md)

## Benchmarks and data handling

- **Transcription.** With models cached, a 150-second Mandarin meeting excerpt took 48.8 seconds by default on an Apple M2, and about 22–23 seconds with ONNX and tuned threads. Polling, downloading, notes, and publishing add to the time from upload to result. [Transcription benchmark and methodology](docs/local-transcription.md)
- **Notes.** Local Qwen3 took 3:24–4:53 to summarize three transcripts from 20–24 minute meetings. [Local/API timings, quality checks, and cost estimates](docs/summary-benchmark.md)
- **Data handling.** Feishu/Lark receives uploads and optional published results. Transcription runs on the processing computer. API notes send the transcript to the configured provider. [API configuration and key storage](docs/setup-api.md)

## Documentation

[Feishu/Lark authorization](docs/setup-feishu-app.md) · [Notes templates](prompts/README.md) · [FAQ](docs/faq.md) · [Changelog](CHANGELOG.md) · [Contributing](CONTRIBUTING.md) · [MIT License](LICENSE)
