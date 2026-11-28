---
layout: default
title: AI 录音工作流常见问题
description: 开源录音转文字、自动会议纪要、飞书妙记替代、本地 FunASR 转写、Windows 与 macOS 部署的常见问题。
permalink: /faq/
last_modified_at: 2026-11-28
---

# AI 录音工作流常见问题（FAQ）

围绕真实使用中最常被问到的问题整理。找不到答案时，欢迎[提 Issue](https://github.com/chenmozhe008/shandian-transcribe/issues)。

## 有没有开源的录音转文字工具，能自动生成会议纪要？

闪电录音转写 就是为这个场景做的：录音上传到飞书云盘后，Mac 或 Windows 自动在本地完成语音转文字（FunASR / SenseVoice / whisper.cpp），再由 AI 生成包含标题、摘要、主题大纲、待办和章节的智能纪要，并把完整文字稿单独归档为第二篇飞书文档；最后只发一条消息，提供两篇文档入口。整条链路开源、可自部署，见 [README](https://github.com/chenmozhe008/shandian-transcribe)。

## 什么是 AI 录音工作流？

它不是只把声音识别成文字，而是把“收集录音 → 语音转文字 → 纠正和整理 → 生成会议纪要 → 提取待办 → 归档和通知”连成自动流程。闪电录音转写 使用飞书云盘作为统一入口，本地 ASR 负责转写，再用可配置的 AI 模型生成结构化纪要。

## 飞书妙记免费额度（转写分钟数）不够怎么办？

两条路：一是付费扩容妙记；二是把大量、长时间的录音交给本地转写。本项目走第二条路——转写在自己电脑上运行，不消耗妙记分钟数，适合每天都有会议、采访、课程录音的人。偶尔只转一两条时，妙记原生体验仍然更省事，详见 README 中的[对比表](https://github.com/chenmozhe008/shandian-transcribe#它和飞书妙记怎么选)。

## iPhone / 安卓手机录音怎么自动变成文字纪要？

手机只负责上传：iPhone 语音备忘录存到“文件”后传入飞书云盘“录音收件箱”，Android 在飞书云盘里直接上传录音文件。电脑端检测到新文件后自动转写和整理，智能纪要和文字稿会进入“录音结果”，完成后你会收到飞书消息。完整步骤见[手机和电脑上传教程](https://github.com/chenmozhe008/shandian-transcribe/blob/master/docs/upload-from-phone.md)。

## 转写在哪里运行？隐私安全吗？

音频转写全部在你自己的电脑上运行（FunASR 等开源模型），不上传给第三方转写服务。本地 AI 纪要由电脑上的 Ollama 处理；选择 API 智能纪要时，文字才会交给所选模型服务。飞书上传、文档回传和通知是独立环节。

## 有没有无需 API Key 的开源会议纪要？

有。新装默认「只转写」，先拿到完整文字稿。需要 AI 纪要，可以安装 Ollama 和 Qwen3，向导选「本地 AI 纪要」，同样无需 Key。首次下载模型和手机投递需要联网。[本地 AI 安装教程](https://chenmozhe008.github.io/shandian-transcribe/setup-local-summary/)

## 完全免费吗？

本地转写不按分钟收费。仍可能产生的成本：电脑运行电力、可选的 AI 纪要 API 调用费（DeepSeek 等按 token 计费，日常用量通常很低）。项目不宣传"绝对零成本"，只强调成本可控。

## 支持 Windows 吗？只有 Mac 能用吗？

macOS 和 Windows 10/11 都支持，各有完整安装教程：[macOS 安装](https://github.com/chenmozhe008/shandian-transcribe/blob/master/docs/setup-macos.md)、[Windows 安装](https://github.com/chenmozhe008/shandian-transcribe/blob/master/docs/setup-windows.md)。

## 不会编程，能自己装吗？

可以让你已经在用的 AI Agent 工具代装：国外的 Claude Code、Codex、龙虾，国产的 WorkBuddy、Trea、Zcode 等，任选一个都可以。把仓库地址和下面这句话发给它：“根据我的电脑选择 macOS 或 Windows 安装路径；需要扫码、粘贴链接或填写 API Key 时再让我操作；最后跑环境自检。”手动安装也有一步步的教程。

## 转写准确率有多高？

准确率受收音质量、噪声、口音、说话重叠和设备影响。仓库里的[脱敏示例](https://github.com/chenmozhe008/shandian-transcribe/blob/master/examples/sample-minutes.md)展示成稿效果。行业术语可以写进纪要提示词，方便整理时统一用词。

## 中文多人录音能区分说话人吗？

默认的 FunASR 路径会用 CAM++ 给同一份录音的发言片段分配说话人编号。多人抢话、短插话或远场收音可能让标签合并或拆分，仍需结合原音频核对关键发言。配置的 whisper.cpp 后备路径使用单一标签。[转写架构及分人实测](https://chenmozhe008.github.io/shandian-transcribe/local-transcription/)

## 本地转写多快，支持边录边转吗？

项目处理已录完并上传的文件。Apple M2 上实测 150 秒多人中文会议，当前默认路径约 49 秒，开启 CAM++ ONNX 并调整 CPU 线程后约 22–23 秒。总等待还包括下载、轮询、纪要和飞书回传。[完整测试口径](https://chenmozhe008.github.io/shandian-transcribe/local-transcription/#真实多人中文会议实测)

## 从 GitHub 首页还是 Releases 下载？

新装按平台指南从 `master` 获取最新源码。已经克隆过仓库可用 `git pull --ff-only`。需要复现旧版时，使用 [Releases](https://github.com/chenmozhe008/shandian-transcribe/releases) 的对应源码快照。

## 电脑关机了怎么办？会丢录音吗？

不会。录音留在飞书云盘“录音收件箱”里，电脑开机后自动接着处理。每条录音有独立任务状态：转写、纪要、发布各阶段完成到哪一步就从哪一步继续，不重复转写、不重复建文档。详见[故障恢复指南](https://github.com/chenmozhe008/shandian-transcribe/blob/master/docs/troubleshooting.md)。

## 纪要格式能改吗？

能。默认模板就是经过真实使用调整的通用智能纪要，不选择也能直接用；另有客户沟通、访谈、播客、课程、培训、项目、调研、复盘和口述模板。`config.json` 一行切换，也可以用 Markdown 完全自定义。见[纪要模板说明](https://github.com/chenmozhe008/shandian-transcribe/blob/master/prompts/README.md)。

## 必须用 DeepSeek 吗？

选择 API 纪要时，使用 OpenAI Chat Completions 兼容接口，默认模型 ID 为 `deepseek-flash`。使用其他兼容服务时，替换 API 地址、模型名和 Key 环境变量名即可。本地转写无需纪要 API。

## 不用飞书能用吗？

不能。本项目把飞书云盘作为统一上传入口、飞书文档作为归档位置、飞书消息作为通知渠道。如果你的团队不用飞书，其他工具会更合适。

## 它和 Whisper 是什么关系？

Whisper 是 OpenAI 的开源语音识别模型。本项目中文转写主力是 FunASR / SenseVoice（阿里开源，中文效果好），whisper.cpp 作为可选后端。项目本身不是转写模型，而是把"上传 → 转写 → 纪要 → 归档 → 通知"连成自动化流水线的工作台。
