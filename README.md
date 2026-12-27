**简体中文** · [English](README.en.md)

# 闪电录音转写

**电脑本地转写免费。手机或电脑上传，文字稿和纪要自动归档到飞书。**

闪电录音转写（Shandian Transcribe）是一款开源的本地录音转文字与自动会议纪要工具。录音上传后，由 Mac 或 Windows 在本机转写成带时间戳、可区分说话人的文字稿。智能纪要可配置 **DeepSeek 等 API**，也可用 **Ollama 本地模型**生成草稿。

[**让 Agent 帮你安装（推荐）**](#快速安装) · [手动安装](#手动安装) · [Windows 显卡加速](docs/setup-windows.md#windows-nvidia-gpu) · [怎么用](#怎么用) · [查看成品](#输出示例) · [项目官网](https://chenmozhe008.github.io/shandian-transcribe/)

![闪电录音转写产品海报，电脑本地转写免费，智能纪要可接 API 或本地模型](docs/assets/shandian-transcribe-poster.jpg)

## 核心优势

### 本地转写免费，长录音也能用自己的电脑处理

经常整理会议、访谈和课程录音时，几十分钟一条，很容易用到云端转写的额度。闪电录音转写把语音识别交给自己的电脑，转写不按分钟付费。只需要文字稿时，安装好转写环境就可以开始，不用申请模型 API Key。

### 手机、电脑里的录音，进入同一个收件箱

iPhone 语音备忘录、Android 录音机、电脑本地音频，以及从微信或百度网盘下载的录音，都可以上传到同一个飞书文件夹。你平时怎么录音可以照旧，首次授权后，配置向导可以准备收件箱、结果文件夹和使用说明；启用后台任务后，上传的文件会进入处理队列。

### 原音频和处理结果各有固定位置

文件存进网盘后，隔几周想找一句原话，通常还得先找到音频再回听。配置好飞书归档后，收到的源音频归入「已接收原始音频」，文字稿和可选的纪要放到「录音结果」。在飞书里可以搜文字、翻待办，也可以按时间戳回到原音频核对。开启通知后，一条飞书消息就能打开已生成的文档。能发卡片时用按钮，账号不支持卡片时用可点的链接。

### 文字稿和纪要各有用途

- **文字稿**按时间排列，在主转写流程中提供说话人编号。访谈、调研和课程可以用来查引文、找主题、核对是谁说的。
- **纪要**单独记录摘要、章节、待办和决策。会议可以快速回看负责人和截止时间，项目组也可以继续用飞书文档协作。
- 内置会议、访谈、课程、客户沟通等 **10 种模板**，可以换成自己的 Markdown 提示词。金额、期限和正式决策适合对照逐字稿复核。

### 上传和处理可以分开

电脑没开机，录音仍可以先传到飞书。处理电脑重新运行后会接着做，已生成的文字稿可以复用，未发出的通知可以单独重试。适合把转写设成日常后台任务。

![处理流程，飞书收件箱接收文件，电脑本地转写，文字稿和可选纪要回到飞书](docs/assets/shandian-workflow.jpg)

## 快速安装

准备一台 **macOS 13+ 或 64 位 Windows 10/11 电脑**，以及能访问飞书云盘的账号。手机用来录音和上传，安装与处理都在电脑上完成。

### 方式一 · 让 Agent 帮你安装（推荐）

如果你已经在用 Codex、Claude Code 或 WorkBuddy，把下面这段发给能在处理电脑上运行终端命令的 Agent。飞书扫码和授权由你本人操作。

```text
请帮我在这台电脑上安装「闪电录音转写」。
仓库：https://github.com/chenmozhe008/shandian-transcribe
请识别我是用 macOS 还是 Windows，按仓库的 AGENTS.md 和对应系统手册安装并运行配置向导。
先配置「只转写」，用 CPU 试跑一条短录音。飞书授权需要我操作时，请告诉我去哪确认。授权后请用向导准备收件箱、结果目录和使用说明。
试跑成功后再开启后台处理，告诉我上传和出稿的位置。如果是有兼容 NVIDIA 独显的 Windows，最后按 Windows 手册加装独立 GPU 环境并试跑，保留 CPU 环境。
```

### 手动安装

- **macOS**：[安装手册](docs/setup-macos.md)涵盖 Homebrew、转写依赖、飞书授权和后台任务。
- **Windows 10/11**：[安装手册](docs/setup-windows.md)。先用 CPU 跑通一条短录音；有兼容的 NVIDIA 独显，推荐再装[显卡加速](docs/setup-windows.md#windows-nvidia-gpu)，保留 CPU 环境以便切回。

两种方式均从主分支获取源码，支持 Git 克隆或[下载源码 ZIP](https://github.com/chenmozhe008/shandian-transcribe/archive/refs/heads/master.zip)后解压。ZIP 用户从手册的依赖安装步骤继续。[历史源码版本](https://github.com/chenmozhe008/shandian-transcribe/releases)

## 怎么用

安装好后，**把录音上传到飞书「录音收件箱」**。电脑会在后台转写，完成后去飞书「录音结果」看文字稿和已启用的纪要。选择只保存在电脑时，到项目的 `output/minutes/` 看稿。

处理电脑关机时也能先上传。电脑上线、后台任务运行后会接着处理。 [手机和电脑怎么上传](docs/upload-from-phone.md) · [没看到结果怎么办](docs/troubleshooting.md) · [纯文本使用说明](使用说明.txt)

## 输出示例

同一条录音的两份文档。文字稿保留原话，纪要提取场地确认、剪辑反馈和采购进展。图片按仓库的示例内容排版。

[打开完整文字稿](examples/sample-transcript.txt) · [打开完整纪要](examples/sample-minutes.md)

![成品示例，左侧为带时间戳的拍摄会议文字稿，右侧为同一条录音的摘要和待办](docs/assets/shandian-output-preview.jpg)

## 智能纪要按需开启

刚装好时直接用**只转写**，电脑免费生成带时间戳的文字稿，无需模型 API Key。想在文字稿之外再要一份纪要，有两种方式：

- **本地纪要**。用 Ollama 在电脑上生成纪要草稿，无模型 API 调用费。 [配置 Ollama](docs/setup-local-summary.md)
- **API 智能纪要**。默认用 `deepseek-flash`，也可换成其他兼容模型。服务商按用量计费，生成纪要时需将文字稿发给所选服务。 [配置 API](docs/setup-api.md) · [约 20 分钟会议的纪要对比](docs/summary-benchmark.md)

[会议、访谈、课程等纪要模板](prompts/README.md)

## 录音转写实测

Apple M2 上，同一段 **2 分 30 秒的中文多人录音**，模型已缓存。

| 转写配置 | 生成文字稿用时 |
| --- | ---: |
| 更新前 | 83.8 秒 |
| 当前默认 | 48.8 秒 |
| 开启可选 ONNX 加速 | 21.8–22.7 秒 |

数据从电脑开始处理录音算到文字稿生成。等电脑接单、文件下载、纪要和飞书回传另计。 [测试条件、说话人区分结果与加速设置](docs/local-transcription.md)

## 和常用工具怎么选

| 你现在怎么做 | 什么时候适合用闪电录音转写 |
| --- | --- |
| **飞书妙记**，主要在飞书内开会，想实时看转写、点时间轴回放 | 要经常处理已经录好的长音频，希望在自己的电脑免费转写，并控制纪要模型和结果归档目录。飞书妙记的原生会议和回放体验仍适合实时使用。 |
| **百度网盘**，主要存储和分享录音文件 | 希望把已有音频做成能搜索、能复核的文字资料。把网盘文件下载后上传至飞书收件箱，后续出稿和归档交给处理电脑。 |
| **MacWhisper**，在 Mac 上打开、导出录音文字，也可监控文件夹自动转写 | 录音来自不同设备，希望用同一个飞书目录收件、自动处理并回传。在 Mac 或 Windows 上都可以部署处理端。 |
| **Meetily 等本地会议助手**，主要在电脑上边开会边录制或转写 | 会议之外还有手机录音、访谈、课程和已有音频，需要把这些文件持续整理进飞书。 |

[飞书妙记说明](https://www.feishu.cn/hc/zh-CN/articles/022111234449-%E6%9F%A5%E7%9C%8B%E5%A6%99%E8%AE%B0) · [百度网盘](https://wangpan.baidu.com/) · [MacWhisper 自动转写](https://docs.macwhisper.com/article/35-automatically-transcribing-files-in-watch-folders) · [Meetily](https://github.com/Zackriya-Solutions/meetily)

[更新记录](CHANGELOG.md) · [问题反馈](https://github.com/chenmozhe008/shandian-transcribe/issues) · [MIT 许可证](LICENSE)
