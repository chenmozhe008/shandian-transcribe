---
layout: default
title: 闪电录音转写 · 开源本地转写与自动会议纪要
description: 把 iPhone、Android 或电脑录音上传到飞书，Windows/macOS 自动本地转写并生成智能纪要和完整文字稿。
permalink: /
last_modified_at: 2026-11-28
---

# 闪电录音转写

闪电录音转写 是一套开源、可自部署的 AI 录音工作流：手机或电脑录音进入飞书云盘后，Mac 或 Windows 自动完成本地语音转文字、AI 智能纪要和完整文字稿的双文档归档，并发出结果通知。

[查看 GitHub 仓库](https://github.com/chenmozhe008/shandian-transcribe) · [macOS 安装](https://github.com/chenmozhe008/shandian-transcribe/blob/master/docs/setup-macos.md) · [Windows 10/11 安装](https://github.com/chenmozhe008/shandian-transcribe/blob/master/docs/setup-windows.md) · [常见问题](https://chenmozhe008.github.io/shandian-transcribe/faq/)

## 一次选好，之后只用上传

按电脑选安装指南，授权飞书并填好文件夹链接，再选一种出稿方式。

| 出稿方式 | 适合谁 |
| --- | --- |
| **只转写** | 先拿到带时间的完整文字稿。新安装默认，无需 Key。 |
| **本地 AI 纪要** | 想在同一台电脑上生成纪要。装 Ollama 和模型即可，无模型 API 调用费。 |
| **API 智能纪要** | 已有 DeepSeek 或其他兼容服务，愿意使用模型 API 生成纪要。 |

用短录音试跑后，开启电脑端后台任务。以后手机传到同一个飞书文件夹，电脑自动处理。[本地 AI 纪要安装](https://chenmozhe008.github.io/shandian-transcribe/setup-local-summary/)

## 本地转写和说话人区分

SenseVoiceSmall 识别文字，FSMN-VAD 切出语音区间，CAM++ 帮助区分不同发言人。2026 年 11 月的开源版更新，在 Apple M2 上把一段 150 秒多人中文会议的本地转写从 83.8 秒降到 48.8 秒，可选 ONNX 加速配合线程设置后约 22–23 秒。结果的文字、时间戳和标签一致。[技术架构、测试方法及限制](https://chenmozhe008.github.io/shandian-transcribe/local-transcription/)

## 它解决什么问题？

录音很容易，录完后的下载、转写、纠错、总结、提取待办、命名和归档才真正耗时。这个项目把它们连成一条可以自动恢复的流水线：

```text
iPhone / Android / 电脑录音
→ 飞书云盘“录音收件箱”
→ Windows / macOS 本地 FunASR 转写
→ 生成完整文字稿，可选本地或 API 纪要
→ 飞书文档归档
→ 飞书消息通知
```

## 为什么选择它？

- **本地转写不消耗妙记分钟数**：适合大量、长期和长录音；
- **不是只输出逐字稿**：直接得到可浏览和继续协作的结构化纪要；
- **设备入口统一**：iPhone、Android、聊天软件音频和电脑文件进入同一个“录音收件箱”；
- **默认好用，也能按场景改**：默认通用智能纪要，另有客户、访谈、播客、课程、培训、项目、调研、复盘、口述和自定义提示词；
- **中断后可以继续**：电脑关机、进程中断或通知失败后按已有阶段恢复；
- **隐私和费用更可控**：音频在本地转写，纪要可用本机模型或你自己的模型 API；
- **普通用户也可借助 AI 工具安装**：使用自己已有的 AI 编程工具，按安装说明完成配置和自检。

本地转写不按分钟收费。API 纪要默认调用 `deepseek-flash`，也可配置其他 OpenAI 兼容模型。API 费用取决于所选模型与文字稿长度。

## 结果长什么样？

![脱敏智能纪要示例](./assets/sample-minutes-preview.jpg)

[查看完整脱敏纪要](https://github.com/chenmozhe008/shandian-transcribe/blob/master/examples/sample-minutes.md)

## 适合谁？

- 每天有大量会议，希望自动形成结构化纪要；
- 采访、调研和客户沟通时间长，人工整理成本高；
- 课程、培训、直播或播客录音需要持续沉淀为文字资料；
- 已经使用飞书，希望上传、通知、文档和协作都留在飞书；
- 对行业术语、纪要结构和待办提取有自己的要求。

偶尔只转一两条录音，飞书妙记通常更省事；完全不使用飞书时，其他工具更合适。

## 开始使用

把下面这段发给你已经在用的 AI Agent 工具即可。国外的 Claude Code、Codex、龙虾，国产的 WorkBuddy、Trea、Zcode 等，任选一个都可以。

```text
帮我部署 https://github.com/chenmozhe008/shandian-transcribe
根据我的电脑选择 macOS 或 Windows 安装路径。
需要扫码、粘贴飞书文件夹链接或填写 API Key 时再让我操作，
最后必须跑环境自检和模拟测试。
```

第一次使用时，先上传一条 30 秒以上、能听清人声的录音；在“录音收件箱”确认文件出现后，保持处理电脑开机联网，等待飞书完成通知。智能纪要和文字稿会分别进入“录音结果”。没有收到结果时，按 [故障恢复指南](https://github.com/chenmozhe008/shandian-transcribe/blob/master/docs/troubleshooting.md) 排查。

安装指南使用最新源码。已有 Git 克隆可运行 `git pull --ff-only`，首次安装从平台指南开始。

[下载主分支源码 ZIP](https://github.com/chenmozhe008/shandian-transcribe/archive/refs/heads/master.zip) · [更新记录](https://github.com/chenmozhe008/shandian-transcribe/blob/master/CHANGELOG.md) · [历史版本](https://github.com/chenmozhe008/shandian-transcribe/releases) · [提交 Issue](https://github.com/chenmozhe008/shandian-transcribe/issues)
