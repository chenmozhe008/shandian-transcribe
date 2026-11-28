---
layout: default
title: 本地 AI 会议纪要｜Ollama 安装与使用
description: 在录音收件箱中用 Ollama 和 Qwen 在电脑上生成中文会议纪要。手机上传飞书后自动转写、整理和归档，无需模型 API Key。
permalink: /setup-local-summary/
---

# 用 Ollama 生成本地 AI 纪要

录音收件箱有三种出稿方式。想先跑通手机上传和文字稿，向导选 **1 只转写**。想在同一台电脑上生成纪要，选 **2 本地 AI 纪要**。已有云端模型服务则选 **3 API 智能纪要**。

## 首次配置

1. 先按平台指南装好录音收件箱和转写环境。[macOS](https://github.com/chenmozhe008/recording-inbox/blob/master/docs/setup-macos.md) · [Windows](https://github.com/chenmozhe008/recording-inbox/blob/master/docs/setup-windows.md)
2. [安装并打开 Ollama](https://ollama.com/download)，在终端运行 `ollama pull qwen3:4b-instruct`。这是约 2.5 GB 的本地模型，首次下载需要联网。[Qwen3 4B](https://ollama.com/library/qwen3:4b-instruct)
3. 回到项目目录运行 `python scripts/setup.py`，贴入飞书文件夹链接，出稿时选 **2 本地 AI 纪要**。向导会保存选项并询问是否运行自检。
4. 上传一条 30 秒以上的录音。用 `python scripts/run.py` 手动试跑一次。确认逐字稿和纪要后，按平台指南开启后台任务。以后保持处理电脑和 Ollama 在线，手机录完上传即可。

选择本地模式后无需创建或填写模型 API Key。要关闭 Ollama 自带的云功能，可按 [Ollama 官方说明](https://docs.ollama.com/faq#how-do-i-disable-ollamas-cloud-features) 在服务设置启用本地模式。录音收件箱只连接本机回环地址，仅选已下载的模型，也会拒绝 Ollama 标为云端的模型。

## 切换模式或模型

随时重新运行配置向导切换出稿方式。已有 API 配置会保留，只有选择 API 模式才会调用对应服务。自定义模型、模板和提示词可以在 `config.json` 修改；例如将已下载的本地模型填入 `ollama_model`。

## 哪些数据会联网

本地 AI 模式下，识别和纪要都在处理电脑上运行，无模型 API 调用费。手机自动投递仍使用飞书云盘，按配置还可发布文档和发送消息。模型首次下载、飞书同步和通知需要网络。可留空飞书结果文件夹、关闭通知，以便生成的文档只留在电脑。

不同电脑的模型速度和内存占用会有差异。程序按稿件长度请求 8K 或 32K 上下文；录音很长、模型不支持该长度或生成中断时，任务会保留逐字稿并提示。可先用几十秒的录音确认结果。生成的是可核对的纪要草稿。实测小模型有时会把建议写成已决定的事项，采用待办、负责人或决策前需对照逐字稿。
