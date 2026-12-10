---
layout: default
title: 闪电录音转写常见问题
description: 了解飞书录音上传、macOS 和 Windows 安装、转写用时、说话人区分以及 Ollama 和 API 纪要。
permalink: /faq/
last_modified_at: 2026-12-10
---

## 安装与使用

### 需要哪些设备和账号？

一台运行 macOS 13+ 或 64 位 Windows 10/11 的处理电脑，以及有权限访问飞书收件箱的账号。手机用来录音和上传。有能操作本机终端的 Agent 时，推荐把安装指令交给它。

[Agent 安装](https://chenmozhe008.github.io/shandian-transcribe/#快速安装) · [macOS 安装](https://github.com/chenmozhe008/shandian-transcribe/blob/master/docs/setup-macos.md) · [Windows 安装](https://github.com/chenmozhe008/shandian-transcribe/blob/master/docs/setup-windows.md)

### Windows 能用 NVIDIA 显卡加速吗？

可以。先用 CPU 跑通一条短录音，再按[显卡加速指南](https://github.com/chenmozhe008/shandian-transcribe/blob/master/docs/setup-windows.md#windows-nvidia-gpu)安装独立环境，确认 CUDA 可用并用同一段录音比较。如果试跑不通过，切回原来的 CPU 环境。

### iPhone、Android 和电脑怎么上传？

在飞书云盘打开「录音收件箱」，使用「上传文件」。iPhone 语音备忘录可先存到「文件」再上传。电脑可将文件拖入收件箱。[各设备的操作步骤](https://github.com/chenmozhe008/shandian-transcribe/blob/master/docs/upload-from-phone.md)

### 电脑关机时能上传吗？

录音可以正常上传并保存在飞书。处理电脑恢复运行且后台任务启动后，会继续接收录音和处理已下载的任务。默认每 3 分钟检查一次，首次下载模型与录音处理时间另计。

### 从 GitHub 首页还是 Releases 下载？

安装指南按 `master` 主分支的源码编写。已有 Git 克隆可在原目录用 `git pull --ff-only` 更新。需要复现历史版本时，使用 [Releases](https://github.com/chenmozhe008/shandian-transcribe/releases) 的源码快照。

## 转写、纪要与费用

### 本地转写多快，支持边录边转吗？

当前版本处理已录完并上传的文件。Apple M2 上，一段 150 秒中文多人录音的默认转写约 49 秒，可选加速约 22–23 秒。这个实验计时到文字稿生成，实际等待还包括飞书检查与下载、可选的纪要和归档。[转写实测](https://chenmozhe008.github.io/shandian-transcribe/local-transcription/)

### 能区分说话人吗？

FunASR 主流程使用 CAM++ 区分发言者，输出本次录音内的编号。重叠发言、较短插话和收音质量会影响分人结果。使用 whisper.cpp 备用路径时采用单一标签。[说话人区分与人工标注对照](https://chenmozhe008.github.io/shandian-transcribe/local-transcription/)

### 有哪几种出稿方式？一定要用 DeepSeek 吗？

新装默认「只转写」。需要纪要时，可选「本地 AI 纪要」，用 Ollama 在电脑上生成草稿。选「API 智能纪要」时默认使用 `deepseek-flash`，也可换成其他兼容 OpenAI Chat Completions 的服务。

[Ollama 配置](https://chenmozhe008.github.io/shandian-transcribe/setup-local-summary/) · [模型 API 配置](https://github.com/chenmozhe008/shandian-transcribe/blob/master/docs/setup-api.md)

### 本地和 API 纪要怎么选？

如果希望在电脑上完成模型推理，可选 Ollama。需要更详的正式纪要，可参考 API 和本地模型的实际对比。公开对照列出了约 20 分钟会议的耗时、计费示例和草稿中发现的具体错误。[纪要对比](https://chenmozhe008.github.io/shandian-transcribe/summary-benchmark/)

### 使用时有哪些费用？

电脑本地转写免费，无需模型 API Key。Ollama 需要下载模型并使用电脑资源。API 纪要按所选模型服务的价格计费。[用量与费用示例](https://chenmozhe008.github.io/shandian-transcribe/summary-benchmark/)

### 录音和文字会发到哪里？

源录音通过飞书云盘上传，再由处理电脑下载并在本地识别。Ollama 在电脑上处理文字，API 纪要把文字稿交给配置的模型服务。启用飞书归档后，生成的文档会回传至结果文件夹。

### 可以改纪要格式吗？

可以。内置模板覆盖会议、访谈、客户沟通、课程等场景，也支持在 `config.json` 指定自定义 Markdown 提示词。[模板与配置方式](https://github.com/chenmozhe008/shandian-transcribe/blob/master/prompts/README.md)

## 适用范围

### 它和飞书妙记怎么选？

如果偶尔处理少量录音，希望直接在手机里完成，飞书妙记的内置流程更简洁。已有固定电脑、需要持续处理长录音或自定义纪要时，闪电录音转写可把识别放在电脑上，并将结果归档到既有飞书文件夹。

### 不使用飞书，可以运行整套流程吗？

整套自动处理流程使用飞书作为录音入口。结果可配置为仅在本地生成 Markdown。FunASR 转写脚本可由开发者单独调用，参见 [转写架构](https://chenmozhe008.github.io/shandian-transcribe/local-transcription/)。

### 没有收到文字稿或通知怎么办？

先确认飞书目录中已有录音，处理电脑在线且后台任务已开启。打开项目 `output/minutes/` 看是否已有生成文件，再排查飞书归档或消息授权。[故障排查](https://github.com/chenmozhe008/shandian-transcribe/blob/master/docs/troubleshooting.md)
