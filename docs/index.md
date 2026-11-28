---
layout: default
title: 闪电录音转写
description: 电脑本地转写免费。手机或电脑上传，文字稿与可选智能纪要自动归档到飞书。
image: /assets/shandian-transcribe-poster.jpg
permalink: /
last_modified_at: 2026-11-28
---

<p class="product-lead"><strong>电脑本地转写免费。手机或电脑上传，文字稿和纪要自动归档到飞书。</strong></p>

闪电录音转写是一款开源的本地录音转文字与自动会议纪要工具。由 Mac 或 Windows 在本机识别录音、区分说话人并生成带时间戳的文字稿。智能纪要可以配置 DeepSeek 等 API，也可以用 Ollama 本地模型生成草稿。

<div class="product-actions">
  <a href="https://github.com/chenmozhe008/shandian-transcribe/blob/master/docs/setup-macos.md">macOS 安装</a>
  <a href="https://github.com/chenmozhe008/shandian-transcribe/blob/master/docs/setup-windows.md">Windows 安装</a>
  <a href="#输出示例">查看成品</a>
  <a href="https://github.com/chenmozhe008/shandian-transcribe">GitHub 源码</a>
</div>

<div class="product-figure">
  <img src="./assets/shandian-transcribe-poster.jpg" alt="闪电录音转写产品海报。电脑本地转写免费，智能纪要可接 API 或本地模型。">
</div>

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

## 和常用工具怎么选

| 常用方式 | 闪电录音转写适合的情况 |
| --- | --- |
| **飞书妙记**适合实时会议和原生音频回放 | 已经有录好的音频，希望长录音在电脑上免费转写，并能自选纪要模型。 |
| **百度网盘**常用于保存和分享原文件 | 想把存过的录音整理成可搜索的资料。可将下载后的文件放到飞书收件箱。 |
| **MacWhisper、Meetily**提供本地识别或会议整理 | 手机和电脑都有录音，希望从同一个飞书目录收件、自动处理并回传结果。 |

[飞书妙记](https://www.feishu.cn/hc/zh-CN/articles/022111234449-%E6%9F%A5%E7%9C%8B%E5%A6%99%E8%AE%B0) · [百度网盘](https://wangpan.baidu.com/) · [MacWhisper](https://docs.macwhisper.com/article/35-automatically-transcribing-files-in-watch-folders) · [Meetily](https://github.com/Zackriya-Solutions/meetily)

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
| **API 智能纪要** | 文字稿与 API 生成的纪要。配置 DeepSeek 或兼容 API，按用量计费。 |

[配置 Ollama](https://chenmozhe008.github.io/shandian-transcribe/setup-local-summary/) · [配置 API](https://github.com/chenmozhe008/shandian-transcribe/blob/master/docs/setup-api.md) · [比较纪要耗时、质量与费用](https://chenmozhe008.github.io/shandian-transcribe/summary-benchmark/)

## 安装并处理第一条录音

1. 按电脑系统选择 [macOS](https://github.com/chenmozhe008/shandian-transcribe/blob/master/docs/setup-macos.md) 或 [Windows](https://github.com/chenmozhe008/shandian-transcribe/blob/master/docs/setup-windows.md) 手册，安装本地转写环境。
2. 授权飞书账号，把收件箱和结果文件夹链接填进配置向导。
3. 选择「只转写」，上传一条 30 秒以上、人声清晰的录音，做一次自检和手动处理。
4. 确认飞书或本机已生成文字稿，再开启后台任务。日常用手机或电脑上传即可。

[手机和电脑上传步骤](https://github.com/chenmozhe008/shandian-transcribe/blob/master/docs/upload-from-phone.md) · [常见问题](https://chenmozhe008.github.io/shandian-transcribe/faq/) · [故障排查](https://github.com/chenmozhe008/shandian-transcribe/blob/master/docs/troubleshooting.md)

## 转写实测与文档

在 Apple M2 上，同一段 150 秒中文多人录音，默认本地转写用时 48.8 秒，开启可选加速后约 22–23 秒。计时到文字稿生成。[测试条件和引擎对比](https://chenmozhe008.github.io/shandian-transcribe/local-transcription/)

[飞书授权](https://github.com/chenmozhe008/shandian-transcribe/blob/master/docs/setup-feishu-app.md) · [纪要模板](https://github.com/chenmozhe008/shandian-transcribe/blob/master/prompts/README.md) · [当前源码 ZIP](https://github.com/chenmozhe008/shandian-transcribe/archive/refs/heads/master.zip) · [更新记录](https://github.com/chenmozhe008/shandian-transcribe/blob/master/CHANGELOG.md)
