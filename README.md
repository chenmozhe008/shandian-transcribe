**简体中文** · [English](README.en.md)

# 闪电录音转写

**本地录音转文字、说话人区分与自动会议纪要。**

闪电录音转写（Shandian Transcribe）是一套面向 macOS 和 Windows 的开源录音处理工具。录音上传至飞书云盘后，电脑自动执行本地转写，生成带时间戳的文字稿，并按配置将文字稿与纪要分别归档至飞书。

[macOS 安装](docs/setup-macos.md) · [Windows 10/11 安装](docs/setup-windows.md) · [查看成品](#输出示例) · [项目网站](https://chenmozhe008.github.io/shandian-transcribe/)

[![CI](https://github.com/chenmozhe008/shandian-transcribe/actions/workflows/ci.yml/badge.svg)](https://github.com/chenmozhe008/shandian-transcribe/actions/workflows/ci.yml) [![License: MIT](https://img.shields.io/badge/License-MIT-green)](LICENSE)

## 输出示例

[智能纪要](examples/sample-minutes.md) · [同一条录音的完整文字稿](examples/sample-transcript.txt)

<a href="examples/sample-minutes.md"><img src="docs/assets/sample-minutes-preview.jpg" alt="纪要示例，展示主题大纲、时间要求和待办" width="720"></a>

示例用于展示文档结构，内容为演示用例。日常处理中，文字稿用于检索和核对原话，纪要用于浏览重点、章节、待办和决策。开启飞书结果归档和消息通知后，两份文档的链接会放在同一条完成消息里。

## 主要功能

- **本地转写与说话人区分**。FunASR / SenseVoice 在电脑上识别录音，提供分段时间戳和说话人编号，便于查找原话。转写无需模型 API Key，也不消耗飞书妙记的转写分钟数。
- **多设备上传，飞书归档**。iPhone、Android 和电脑可以向同一个飞书文件夹上传文件。后台任务默认每 3 分钟检查一次，识别完成后按配置归档并通知。
- **三种出稿方式**。可以只生成文字稿，用 Ollama 在本机生成纪要草稿，也可以接入 DeepSeek 或其他兼容 API。内置会议、访谈、课程、客户沟通等 10 种模板，支持自定义 Markdown 提示词。
- **中断后按阶段恢复**。电脑关机时，未下载的录音保留在飞书。恢复运行后继续处理。已生成的文字稿可以复用，通知失败可单独重试。

| 场景 | 典型用法 |
| --- | --- |
| 会议与客户沟通 | 从纪要查阅待办、时间要求和决策，再用逐字稿核对关键表述。 |
| 采访与调研 | 按说话人及时间戳查找引文，回听对应音频。 |
| 课程与培训 | 保留完整讲述，按纪要章节定位主题。 |

## 安装与首次运行

使用一台可以运行处理任务的 Mac 或 Windows 电脑，以及有权限访问录音文件夹的飞书账号。按照对应平台指南安装依赖，完成飞书授权与配置向导。

[macOS 安装与首次试跑](docs/setup-macos.md) · [Windows 10/11 安装与首次试跑](docs/setup-windows.md)

首次建议选择 **只转写**，上传一条 30 秒以上的清晰录音，确认已获得文字稿后再开启后台处理。配置后可随时重跑向导切换模式。

| 模式 | 产物 | 模型费用与要求 |
| --- | --- | --- |
| **只转写**（新装默认） | 带时间戳的文字稿 | 无需模型 Key |
| **本地 AI 纪要** | 文字稿和纪要草稿 | 安装 [Ollama 和本地模型](docs/setup-local-summary.md)，无需模型 Key |
| **API 智能纪要** | 文字稿和智能纪要 | 使用 [DeepSeek 或兼容 API](docs/setup-api.md)，按服务商用量计费 |

<details>
<summary>使用 AI 编程工具辅助安装</summary>

把以下要求发给你已经在使用的工具。飞书登录及授权在浏览器内由你确认，API Key 只在本机输入。

```text
请按 https://github.com/chenmozhe008/shandian-transcribe 的对应平台文档安装。
使用“只转写”完成首次试跑，先执行环境自检。飞书授权和文件夹链接由我提供。
首次生成文字稿并核对后，再配置后台任务。
```

</details>

已有 Git 安装可在原目录运行 `git pull --ff-only` 更新。需要手动下载时，可获取 [当前源码 ZIP](https://github.com/chenmozhe008/shandian-transcribe/archive/refs/heads/master.zip) 或 [历史版本源码](https://github.com/chenmozhe008/shandian-transcribe/releases)。

## 日常使用

录音或视频上传到飞书云盘的「录音收件箱」。电脑运行后台任务时会自动处理。设置了「录音结果」文件夹的用户可在飞书查看文档，也可以在处理电脑的 `output/minutes/` 找到 Markdown 文件。

[iPhone、Android 和电脑上传步骤](docs/upload-from-phone.md) · [查看处理状态与排查问题](docs/troubleshooting.md)

## 实测与数据处理

- **转写**。在 Apple M2 上，150 秒中文多人会议的默认本地转写用时 48.8 秒。启用可选加速后约 22–23 秒，计时到逐字稿生成。[转写与说话人实测](docs/local-transcription.md)
- **纪要**。从已有逐字稿开始，三条约 20–24 分钟的会议使用本地 Qwen3 4B Instruct 生成纪要，用时 3 分 24 秒至 4 分 53 秒。对比页同时列出 DeepSeek 历史用时、成本估算和质量抽查。[纪要耗时、质量与费用](docs/summary-benchmark.md)
- **数据去向**。飞书用于接收录音和按配置归档文档。音频识别在处理电脑上运行；选择 API 纪要时，程序把文字稿交给所配置的模型服务处理。纪要中的金额、期限、负责人及决策可用文字稿复核。[模型配置与 Key 管理](docs/setup-api.md)

## 文档

- [飞书文件夹、账号授权和通知](docs/setup-feishu-app.md)
- [纪要模板和自定义提示词](prompts/README.md)
- [常见问题](docs/faq.md) · [故障恢复](docs/troubleshooting.md)
- [更新记录](CHANGELOG.md) · [贡献与反馈](CONTRIBUTING.md) · [维护者文档](docs/maintainers/README.md)
