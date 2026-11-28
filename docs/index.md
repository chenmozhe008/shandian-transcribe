---
layout: default
title: 闪电录音转写 · 本地转写与自动会议纪要
description: 带时间戳的本地转写、说话人区分、可选 AI 纪要与飞书自动归档。支持 macOS 和 Windows。
permalink: /
last_modified_at: 2026-11-28
---

将手机或电脑里的会议、访谈和课程录音上传至飞书云盘。Mac 或 Windows 自动转写，生成带时间戳的文字稿，并按配置将文字稿、纪要和查看链接送回飞书。

[macOS 安装](https://github.com/chenmozhe008/shandian-transcribe/blob/master/docs/setup-macos.md) · [Windows 10/11 安装](https://github.com/chenmozhe008/shandian-transcribe/blob/master/docs/setup-windows.md) · [GitHub 源码](https://github.com/chenmozhe008/shandian-transcribe)

## 输出示例

[查看智能纪要](https://github.com/chenmozhe008/shandian-transcribe/blob/master/examples/sample-minutes.md) · [查看对应文字稿](https://github.com/chenmozhe008/shandian-transcribe/blob/master/examples/sample-transcript.txt)

![演示纪要，包含主题大纲和待办](./assets/sample-minutes-preview.jpg)

纪要用于查看主题、章节、待办和决策；完整文字稿用来检索与核对原话。上图为文档结构示例。

## 主要功能

- **本地录音转文字**。FunASR / SenseVoice 在电脑上处理录音，生成分段时间戳和说话人编号，无需模型 API Key。
- **飞书自动归档**。后台任务默认每 3 分钟检查收件箱。配置结果文件夹和消息通知后，飞书会收到生成的文档及其查看链接。
- **按阶段恢复**。未处理的录音留在收件箱，电脑恢复运行后继续处理；已完成的阶段可以复用。
- **可自定义的纪要结构**。内置会议、访谈、客户沟通和课程等场景模板，也可用自己的 Markdown 提示词。

## 三种出稿方式

| 出稿方式 | 产物 | 模型要求 |
| --- | --- | --- |
| 只转写（新装默认） | 完整文字稿 | 无需模型 Key |
| 本地 AI 纪要 | 文字稿与纪要草稿 | 安装 Ollama 和本地模型 |
| API 智能纪要 | 文字稿与智能纪要 | 配置 DeepSeek 或兼容 API |

[本地 AI 纪要安装](https://chenmozhe008.github.io/shandian-transcribe/setup-local-summary/) · [API 配置](https://github.com/chenmozhe008/shandian-transcribe/blob/master/docs/setup-api.md) · [纪要耗时、质量与费用](https://chenmozhe008.github.io/shandian-transcribe/summary-benchmark/)

## 首次运行

1. 按电脑系统选择安装指南，完成依赖安装、飞书授权和配置向导。
2. 选择「只转写」，上传一条 30 秒以上的清晰录音，按指南手动处理一次。
3. 确认收到文字稿，再开启电脑端后台任务。

[iPhone、Android 和电脑上传](https://github.com/chenmozhe008/shandian-transcribe/blob/master/docs/upload-from-phone.md) · [常见问题](https://chenmozhe008.github.io/shandian-transcribe/faq/) · [故障排查](https://github.com/chenmozhe008/shandian-transcribe/blob/master/docs/troubleshooting.md)

## 转写实测

在 Apple M2 上，同一段 150 秒中文多人录音的默认本地转写用时 48.8 秒。使用可选加速后约 22–23 秒，计时到文字稿生成。[测试条件、分人结果和其他引擎对照](https://chenmozhe008.github.io/shandian-transcribe/local-transcription/)

[当前源码 ZIP](https://github.com/chenmozhe008/shandian-transcribe/archive/refs/heads/master.zip) · [更新记录](https://github.com/chenmozhe008/shandian-transcribe/blob/master/CHANGELOG.md) · [历史版本](https://github.com/chenmozhe008/shandian-transcribe/releases) · [问题反馈](https://github.com/chenmozhe008/shandian-transcribe/issues)
