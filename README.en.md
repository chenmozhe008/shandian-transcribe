[简体中文](README.md) · **English**

# Shandian Transcribe

**Free local transcription with automatic Feishu/Lark archiving.**

Shandian Transcribe is an open-source recording workflow for macOS and Windows. Drop audio from a phone or computer into a Feishu/Lark Drive folder. The processing computer transcribes it locally, then saves the time-stamped transcript and optional notes to separate documents when Feishu/Lark output is configured.

[Install on macOS](docs/setup-macos.md) · [Install on Windows 10/11](docs/setup-windows.md) · [View sample output](#sample-output) · [Project website](https://chenmozhe008.github.io/shandian-transcribe/)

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

## Install and process a recording

You need a macOS or Windows computer and a Feishu/Lark account with access to the recording folder. Follow the platform guide for prerequisites, authorization, and the setup wizard.

[macOS installation](docs/setup-macos.md) · [Windows 10/11 installation](docs/setup-windows.md)

Start with **Transcript only**. Upload a clear recording of at least 30 seconds, verify the result, then enable the background task.

| Mode | Output | Requirements |
| --- | --- | --- |
| **Transcript only** (installation default) | Time-stamped transcript | No model API key |
| **Local AI notes** | Transcript and draft notes | [Ollama and a local model](docs/setup-local-summary.md) |
| **API notes** | Transcript and meeting notes | [DeepSeek or a compatible API](docs/setup-api.md), billed according to the provider |

Existing Git installations can update with `git pull --ff-only` from the project directory. You can also download the [current source ZIP](https://github.com/chenmozhe008/shandian-transcribe/archive/refs/heads/master.zip) or a [versioned source snapshot](https://github.com/chenmozhe008/shandian-transcribe/releases). For AI-assisted setup, use the [deployment guide](AGENTS.md).

## Daily use

Upload a recording to the inbox in Feishu/Lark Drive. Once processing completes, open the configured results folder or find the generated Markdown in `output/minutes/`.

[Upload from a phone or computer](docs/upload-from-phone.md) · [Troubleshooting](docs/troubleshooting.md)

## Benchmarks and data handling

- **Transcription.** A 150-second Mandarin meeting excerpt took 48.8 seconds by default on an Apple M2, and about 22–23 seconds with optional acceleration. [Transcription benchmark and methodology](docs/local-transcription.md)
- **Notes.** Local Qwen3 took 3:24–4:53 to summarize three transcripts from 20–24 minute meetings. [Local/API timings, quality checks, and cost estimates](docs/summary-benchmark.md)
- **Data handling.** Feishu/Lark receives uploads and optional published results. Transcription runs on the processing computer. API notes send the transcript to the configured provider. [API configuration and key storage](docs/setup-api.md)

## Documentation

[Feishu/Lark authorization](docs/setup-feishu-app.md) · [Notes templates](prompts/README.md) · [FAQ](docs/faq.md) · [Changelog](CHANGELOG.md) · [Contributing](CONTRIBUTING.md) · [MIT License](LICENSE)
