---
layout: default
title: 处理第一条录音
description: 手机录完上传，用 Mac 或 Windows 手动跑一遍，在电脑或飞书找到第一份文字稿。
permalink: /first-recording/
---

<nav class="first-recording-nav" aria-label="首次录音导航">
  <a href="https://chenmozhe008.github.io/shandian-transcribe/#快速安装">返回安装入口</a>
  <a href="#3-在处理电脑手动跑一次">试跑命令</a>
  <a href="#4-打开文字稿确认成功">去哪里看稿</a>
</nav>

# 处理第一条录音

这一步用来确认手机上传、电脑转写和结果归档都已配置好。先按平台手册完成依赖安装、飞书授权和配置向导。

[macOS 安装手册](https://github.com/chenmozhe008/shandian-transcribe/blob/master/docs/setup-macos.md) · [Windows 10/11 安装手册](https://github.com/chenmozhe008/shandian-transcribe/blob/master/docs/setup-windows.md)

## 1. 先选「只转写」

配置向导问「出稿方式」时选 **1 只转写**。首次试跑会生成一份文字稿，无需模型 API Key。想同时验证飞书归档，就在向导填入「录音结果」文件夹链接。只想在电脑查看文字稿，结果文件夹输入 `-`，并可关闭通知。

## 2. 上传一条容易认出来的录音

用手机录 **30–60 秒**清晰人声，命名为「首次转写测试」。在飞书云盘打开你刚才配置的**「录音收件箱」**，点上传文件。iPhone 用语音备忘录录完后，可先通过「分享 → 存储到文件」保存，再从飞书选这个文件。也可以在电脑直接把 MP3 或 M4A 拖进同一个文件夹。

确认飞书文件列表里已经看到录音，再回到处理电脑。源文件上传到「录音收件箱」，文字稿生成后去「录音结果」查看。

## 3. 在处理电脑手动跑一次

把终端切到解压或克隆得到的项目文件夹，也就是能看到 `scripts` 和 `config.json` 的目录。先运行第一条，确认自检通过，再运行第二条。已经在向导里完成自检的，可以直接执行第二条。

**macOS 终端**

```bash
./asr-venv/bin/python scripts/setup_check.py
./asr-venv/bin/python scripts/run.py
```

**Windows PowerShell**

```powershell
.\asr-venv\Scripts\python.exe scripts\setup_check.py
.\asr-venv\Scripts\python.exe scripts\run.py
```

如果由 Agent 协助，上传成功后告诉它「录音已传到收件箱，请现在运行自检和试跑，并告诉我输出在哪里」。手动运行会立即检查收件箱。首次转写可能需要联网下载模型，等终端这轮运行结束再去找稿。

## 4. 打开文字稿，确认成功

| 去哪里 | 看什么 |
| --- | --- |
| **处理电脑 → 项目文件夹 → `output/minutes/`** | 找名称包含「首次转写测试」且以「文字稿.md」结尾的文件，打开后能读到你刚才说的话和时间戳。 |
| **飞书云盘 →「录音结果」** | 填过结果文件夹链接时，这里还会有同一条录音的文字稿文档。 |
| **飞书消息** | 启用通知时会收到完成消息。消息是可选提醒，文字稿才是验收结果。 |

看到录音移入「已接收原始音频」表示电脑已接手。首次排查以本地文字稿为准，稿件没出现时看终端输出或[故障排查](https://github.com/chenmozhe008/shandian-transcribe/blob/master/docs/troubleshooting.md)。

## 第一次跑通以后

回到平台手册开启后台处理：[macOS](https://github.com/chenmozhe008/shandian-transcribe/blob/master/docs/setup-macos.md#5-开启后台处理) · [Windows](https://github.com/chenmozhe008/shandian-transcribe/blob/master/docs/setup-windows.md#5-开启后台处理)。以后只需从手机或电脑上传，处理电脑在线时每 3 分钟检查一次。想额外生成会议纪要，可以再配置 [Ollama 本地纪要](https://chenmozhe008.github.io/shandian-transcribe/setup-local-summary/) 或 [API 智能纪要](https://github.com/chenmozhe008/shandian-transcribe/blob/master/docs/setup-api.md)。
