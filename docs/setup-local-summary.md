---
layout: default
title: 本地 AI 会议纪要｜Ollama 安装与使用
description: 在闪电录音转写中用 Ollama 和 Qwen 在电脑上生成中文会议纪要。手机上传飞书后自动转写、整理和归档，无需模型 API Key。
permalink: /setup-local-summary/
---

# 用 Ollama 生成本地 AI 纪要

FunASR 负责听音频、识别文字并分配说话人。Ollama 读取已有文字稿，完成主题大纲、摘要、章节和待办的整理。

闪电录音转写有三种出稿方式，随时可通过 `python scripts/setup.py` 切换：

- **1 只转写**：最快跑通手机上传和逐字稿，无需模型 API Key。
- **2 本地 AI 纪要（开源模型）**：免注册、免 API Key、零调用费、内容留在处理电脑；适合 **30 分钟以内的日常会议草稿**。
- **3 API 智能纪要（DeepSeek 等）**：单篇几分钱、速度快、结构与准确性更稳；**1 小时以上的长录音，或需要直接发给团队的正式纪要，建议优先选 API**。

## 首次配置

1. 先按平台指南装好闪电录音转写和转写环境。[macOS](https://github.com/chenmozhe008/shandian-transcribe/blob/master/docs/setup-macos.md) · [Windows](https://github.com/chenmozhe008/shandian-transcribe/blob/master/docs/setup-windows.md)
2. [安装并打开 Ollama](https://ollama.com/download)（Windows 也可运行 `winget install Ollama.Ollama`，macOS 可用 `brew install --cask ollama`）。
3. 回到项目目录运行 `python scripts/setup.py`，出稿方式选 **2 本地 AI 纪要**。向导会自动检测本机 Ollama，并引导一键下载约 2.5 GB 的开源模型（支持**国内魔搭 ModelScope 加速源**与 Ollama 官方源二选一）。如需手动拉取，可任选其一：
   - 国内加速（推荐）：`ollama pull modelscope.cn/Qwen/Qwen3-4B-GGUF`（对应 `config.json` 的 `ollama_model` 填 `modelscope.cn/Qwen/Qwen3-4B-GGUF`）
   - 官方源：`ollama pull qwen3:4b-instruct`（[Qwen3 4B](https://ollama.com/library/qwen3:4b-instruct)）
4. 上传一条 30 秒以上的录音。用 `python scripts/run.py` 手动试跑一次。确认逐字稿和纪要后，按平台指南开启后台任务。以后保持处理电脑和 Ollama 在线，手机录完上传即可。

选择本地模式后无需创建或填写模型 API Key。要关闭 Ollama 自带的云功能，可按 [Ollama 官方说明](https://docs.ollama.com/faq#how-do-i-disable-ollamas-cloud-features) 在服务设置启用本地模式。闪电录音转写只连接本机回环地址，仅选已下载的模型，也会拒绝 Ollama 标为云端的模型。

## 实测速度和纪要质量

要对照录音约 20 分钟时本地和 API 的等待时间，请看 [DeepSeek Flash 与 Ollama 纪要对照](https://chenmozhe008.github.io/shandian-transcribe/summary-benchmark/)。

| Apple M2 实测 | 已观察到的结果 |
| --- | --- |
| 150 秒 AISHELL-4 中文多人会议，早期全流程试跑 | 当时的 SenseVoice 配置约 65 秒出逐字稿，已加载的 Qwen3 4B Instruct 另用约 47 秒出纪要草稿。当前转写时间参见转写专项实测。 |
| 带已知事实的短文字稿 | 模型保留了方案取舍、五千元预算、负责人和截止时间。首次加载模型连同生成约 98 秒，测试模型文件放在外置盘。 |
| 真实会议草稿核对 | 主要议题被提取出来，但部分建议被误列为已定事项，还出现了原文没有明确交办的补货任务。 |

上述计时覆盖本机处理，飞书上传、轮询和回传另计。公开版尚未发布一至两小时录音的本地纪要实测。[转写专项实测](https://chenmozhe008.github.io/shandian-transcribe/local-transcription/)

## 切换模式或模型

随时重新运行配置向导切换出稿方式。已有 API 配置会保留，只有选择 API 模式才会调用对应服务。自定义模型、模板和提示词可以在 `config.json` 修改；例如将已下载的本地模型填入 `ollama_model`。

## 哪些数据会联网

本地 AI 模式下，识别和纪要都在处理电脑上运行，无模型 API 调用费。手机自动投递仍使用飞书云盘，按配置还可发布文档和发送消息。模型首次下载、飞书同步和通知需要网络。可留空飞书结果文件夹、关闭通知，以便生成的文档只留在电脑。

不同电脑的模型速度和内存占用会有差异。程序按稿件长度请求 8K 或 32K 上下文；录音很长、模型不支持该长度或生成中断时，任务会保留逐字稿并提示。可先用几十秒的录音确认结果。生成的是可核对的纪要草稿。实测小模型有时会把建议写成已决定的事项，采用待办、负责人或决策前需对照逐字稿。
