---
layout: default
title: 闪电录音转写
description: 电脑本地转写免费。手机或电脑上传，文字稿与可选智能纪要自动归档到飞书。
image: /assets/shandian-transcribe-poster.jpg
permalink: /
last_modified_at: 2026-11-28
---

<div class="product-actions">
  <a href="#快速安装">Agent 帮你安装（推荐）</a>
  <a href="#手动安装">手动安装</a>
  <a href="https://chenmozhe008.github.io/shandian-transcribe/first-recording/">处理第一条录音</a>
  <a href="#输出示例">查看成品</a>
</div>

<div class="product-figure">
  <img src="./assets/shandian-transcribe-poster.jpg" alt="闪电录音转写产品海报。电脑本地转写免费，智能纪要可接 API 或本地模型。">
</div>

闪电录音转写是一款开源的本地录音转文字与自动会议纪要工具。由 Mac 或 Windows 在本机识别录音、区分说话人并生成带时间戳的文字稿。智能纪要可以配置 DeepSeek 等 API，也可以用 Ollama 本地模型生成草稿。

## 核心优势

### 本地转写免费

会议、访谈和课程录音经常几十分钟一条。语音识别在自己的电脑上运行，转写不按分钟付费。首次可以选「只转写」，直接得到带时间戳的文字稿。

### 手机和电脑共用一个录音收件箱

iPhone 语音备忘录、Android 录音机、电脑音频，以及从微信或百度网盘下载的录音，都可以上传到飞书收件箱。配置后台处理后，电脑会自动接收新文件。电脑暂时关机时，源文件留在飞书，恢复运行后继续处理。

### 原音频、文字稿和纪要都有固定位置

源音频接收后归入「已接收原始音频」，输出的文字稿和纪要归档到「录音结果」。翻旧录音时，可以先在文字里查关键字，再根据时标对照音频。启用通知后，两份文档的链接通过一条飞书消息返回。

### 一份文字稿查原话，一份纪要看重点

访谈可按说话人查引文，会议可查看待办、期限和决策，课程可按章节定位内容。内置 10 种纪要模板，也可以使用自己的 Markdown 提示词。

<div class="product-figure">
  <img src="./assets/shandian-workflow.jpg" alt="流程图。飞书收件箱接收手机和电脑的录音，电脑本地转写，飞书归档文字稿与可选纪要。">
</div>

## 快速安装

准备一台 **macOS 13+ 或 64 位 Windows 10/11 电脑**，以及能访问飞书云盘的账号。手机负责录音和上传，电脑负责转写。

### 方式一 · 让 Agent 帮你安装（推荐）

把下面这段复制给电脑上的 Codex、Claude Code 或 Cursor。Agent 可以安装依赖、启动配置向导和试跑，飞书扫码与授权由你本人完成。

```text
请帮我在这台电脑上安装「闪电录音转写」。
仓库：https://github.com/chenmozhe008/shandian-transcribe
请识别我是用 macOS 还是 Windows，按仓库的 AGENTS.md 和对应系统手册安装并运行配置向导。
第一次选「只转写」。需要飞书扫码、文件夹链接或上传测试录音时，请告诉我在哪操作。
确认能打开第一份文字稿后，再帮我开启后台处理，并告诉我以后上传和看稿的位置。
```

### 手动安装

[macOS 安装手册](https://github.com/chenmozhe008/shandian-transcribe/blob/master/docs/setup-macos.md) · [Windows 10/11 安装手册](https://github.com/chenmozhe008/shandian-transcribe/blob/master/docs/setup-windows.md)

两份手册都包括安装依赖、授权飞书、配置向导和开启后台任务。可以用 Git 克隆，也可以[下载源码 ZIP](https://github.com/chenmozhe008/shandian-transcribe/archive/refs/heads/master.zip)解压后按手册配置。

## 处理第一条录音

1. **先在向导选「1 只转写」。** 填好飞书「录音收件箱」链接。想在飞书看稿，再填「录音结果」链接。
2. **录一段 30–60 秒的语音。** 命名为「首次转写测试」，上传到配置好的飞书「录音收件箱」。
3. **回到电脑试跑。** 有 Agent 就告诉它「录音已上传，请自检并试跑」。自己操作时，按[系统命令](https://chenmozhe008.github.io/shandian-transcribe/first-recording/#3-在处理电脑手动跑一次)运行。
4. **打开文字稿。** 到项目的 `output/minutes/` 看，或在飞书「录音结果」查看已回传的文档。看到文字和时间戳后，再启用后台处理。

[查看第一条录音的完整步骤](https://chenmozhe008.github.io/shandian-transcribe/first-recording/)

首次出稿后开启后台处理。以后用手机或电脑往同一个飞书收件箱上传即可。[日常上传步骤](https://github.com/chenmozhe008/shandian-transcribe/blob/master/docs/upload-from-phone.md)

## 输出示例

同一条录音分别生成文字稿和纪要。下图是仓库示例的排版，内容可直接核对。

[查看完整文字稿](https://github.com/chenmozhe008/shandian-transcribe/blob/master/examples/sample-transcript.txt) · [查看完整纪要](https://github.com/chenmozhe008/shandian-transcribe/blob/master/examples/sample-minutes.md)

<div class="product-figure">
  <img src="./assets/shandian-output-preview.jpg" alt="示例。左侧是带时间戳的完整文字稿，右侧是同一条录音的摘要与待办。">
</div>

## 三种出稿方式

| 出稿方式 | 内容及配置 |
| --- | --- |
| **只转写**（新装默认） | 免费在电脑生成文字稿，无需模型 API Key。 |
| **本地 AI 纪要** | 文字稿与本地生成的纪要草稿。安装 Ollama 和模型，没有模型 API 调用费。 |
| **API 智能纪要** | 文字稿与 API 生成的纪要。默认 `deepseek-flash`，可配其他兼容模型，按用量计费。 |

[配置 Ollama](https://chenmozhe008.github.io/shandian-transcribe/setup-local-summary/) · [配置 API](https://github.com/chenmozhe008/shandian-transcribe/blob/master/docs/setup-api.md) · [比较纪要耗时、质量与费用](https://chenmozhe008.github.io/shandian-transcribe/summary-benchmark/)

## 和常用工具怎么选

| 常用方式 | 闪电录音转写适合的情况 |
| --- | --- |
| **飞书妙记**适合实时会议和原生音频回放 | 已经有录好的音频，希望长录音在电脑上免费转写，并能自选纪要模型。 |
| **百度网盘**常用于保存和分享原文件 | 想把存过的录音整理成可搜索的资料。可将下载后的文件放到飞书收件箱。 |
| **MacWhisper、Meetily**提供本地识别或会议整理 | 手机和电脑都有录音，希望从同一个飞书目录收件、自动处理并回传结果。 |

[飞书妙记](https://www.feishu.cn/hc/zh-CN/articles/022111234449-%E6%9F%A5%E7%9C%8B%E5%A6%99%E8%AE%B0) · [百度网盘](https://wangpan.baidu.com/) · [MacWhisper](https://docs.macwhisper.com/article/35-automatically-transcribing-files-in-watch-folders) · [Meetily](https://github.com/Zackriya-Solutions/meetily)

## 转写实测与文档

**上传后要等多久？** 处理电脑先等下一轮检查收件箱并下载，再本地转写，按需生成纪要，最后回传飞书。后台默认每 3 分钟检查一次，首次模型下载或已有任务排队会增加等待。

在 Apple M2 上，同一段 150 秒中文多人录音，默认本地转写用时 48.8 秒，可选的 ONNX + 1/4 线程配置约 22–23 秒。模型已缓存，计时到文字稿生成。[测试条件和引擎对比](https://chenmozhe008.github.io/shandian-transcribe/local-transcription/)

[常见问题](https://chenmozhe008.github.io/shandian-transcribe/faq/) · [故障排查](https://github.com/chenmozhe008/shandian-transcribe/blob/master/docs/troubleshooting.md) · [飞书授权](https://github.com/chenmozhe008/shandian-transcribe/blob/master/docs/setup-feishu-app.md) · [纪要模板](https://github.com/chenmozhe008/shandian-transcribe/blob/master/prompts/README.md) · [GitHub 源码](https://github.com/chenmozhe008/shandian-transcribe) · [更新记录](https://github.com/chenmozhe008/shandian-transcribe/blob/master/CHANGELOG.md)
