**简体中文** · [English](README.en.md)

# 闪电录音转写

**电脑本地转写免费。手机或电脑上传，文字稿和纪要自动归档到飞书。**

闪电录音转写（Shandian Transcribe）是一款开源的本地录音转文字与自动会议纪要工具。录音上传后，由 Mac 或 Windows 在本机转写成带时间戳、可区分说话人的文字稿。智能纪要可配置 **DeepSeek 等 API**，也可用 **Ollama 本地模型**生成草稿。

[macOS 安装](docs/setup-macos.md) · [Windows 10/11 安装](docs/setup-windows.md) · [查看文字稿与纪要](#输出示例) · [项目官网](https://chenmozhe008.github.io/shandian-transcribe/)

![闪电录音转写产品海报，电脑本地转写免费，智能纪要可接 API 或本地模型](docs/assets/shandian-transcribe-poster.jpg)

## 核心优势

### 本地转写免费，长录音也能用自己的电脑处理

经常整理会议、访谈和课程录音时，几十分钟一条，很容易用到云端转写的额度。闪电录音转写把语音识别交给自己的电脑，转写不按分钟付费。只需要文字稿时，安装好转写环境就可以开始，不用申请模型 API Key。

### 手机、电脑里的录音，进入同一个收件箱

iPhone 语音备忘录、Android 录音机、电脑本地音频，以及从微信或百度网盘下载的录音，都可以上传到同一个飞书文件夹。你平时怎么录音可以照旧，配置好处理电脑和后台任务后，上传的文件便会自动进入队列。

### 原音频和处理结果各有固定位置

文件存进网盘后，隔几周想找一句原话，通常还得先找到音频再回听。配置好飞书归档后，收到的源音频归入「已接收原始音频」，文字稿和可选的纪要放到「录音结果」。在飞书里可以搜文字、翻待办，也可以按时间戳回到原音频核对。开启消息通知后，两份文档通过一条完成消息返回。

### 文字稿和纪要各有用途

- **文字稿**按时间排列，在主转写流程中提供说话人编号。访谈、调研和课程可以用来查引文、找主题、核对是谁说的。
- **纪要**单独记录摘要、章节、待办和决策。会议可以快速回看负责人和截止时间，项目组也可以继续用飞书文档协作。
- 内置会议、访谈、课程、客户沟通等 **10 种模板**，可以换成自己的 Markdown 提示词。金额、期限和正式决策适合对照逐字稿复核。

### 上传和处理可以分开

电脑没开机，录音仍可以先传到飞书。处理电脑重新运行后会接着做，已生成的文字稿可以复用，未发出的通知可以单独重试。适合把转写设成日常后台任务。

![处理流程，飞书收件箱接收文件，电脑本地转写，文字稿和可选纪要回到飞书](docs/assets/shandian-workflow.jpg)

## 和常用工具怎么选

| 你现在怎么做 | 什么时候适合用闪电录音转写 |
| --- | --- |
| **飞书妙记**，主要在飞书内开会，想实时看转写、点时间轴回放 | 要经常处理已经录好的长音频，希望在自己的电脑免费转写，并控制纪要模型和结果归档目录。飞书妙记的原生会议和回放体验仍适合实时使用。 |
| **百度网盘**，主要存储和分享录音文件 | 希望把已有音频做成能搜索、能复核的文字资料。把网盘文件下载后上传至飞书收件箱，后续出稿和归档交给处理电脑。 |
| **MacWhisper**，在 Mac 上打开、导出录音文字，也可监控文件夹自动转写 | 录音来自不同设备，希望用同一个飞书目录收件、自动处理并回传。在 Mac 或 Windows 上都可以部署处理端。 |
| **Meetily 等本地会议助手**，主要在电脑上边开会边录制或转写 | 会议之外还有手机录音、访谈、课程和已有音频，需要把这些文件持续整理进飞书。 |

[飞书妙记说明](https://www.feishu.cn/hc/zh-CN/articles/022111234449-%E6%9F%A5%E7%9C%8B%E5%A6%99%E8%AE%B0) · [百度网盘](https://wangpan.baidu.com/) · [MacWhisper 自动转写](https://docs.macwhisper.com/article/35-automatically-transcribing-files-in-watch-folders) · [Meetily](https://github.com/Zackriya-Solutions/meetily)

## 输出示例

同一条录音的两份文档。文字稿保留原话，纪要提取场地确认、剪辑反馈和采购进展。图片按仓库的示例内容排版。

[打开完整文字稿](examples/sample-transcript.txt) · [打开完整纪要](examples/sample-minutes.md)

![成品示例，左侧为带时间戳的拍摄会议文字稿，右侧为同一条录音的摘要和待办](docs/assets/shandian-output-preview.jpg)

## 三种出稿方式

| 模式 | 产物 | 配置及费用 |
| --- | --- | --- |
| **只转写**（新装默认） | 带时间戳的文字稿 | 电脑本地转写免费，无需模型 API Key。 |
| **本地 AI 纪要** | 文字稿和本地纪要草稿 | 安装 [Ollama 和本地模型](docs/setup-local-summary.md)，没有模型 API 调用费。 |
| **API 智能纪要** | 文字稿和 API 生成的纪要 | 配置 [DeepSeek 或兼容 API](docs/setup-api.md)，纪要按服务商用量计费。 |

三种模式的语音识别都在电脑上完成。源音频从飞书云盘上传与下载。选 API 纪要时，文字稿会发送给配置的模型服务；选本地纪要时，这一步在处理电脑上运行。

## 安装与首次运行

准备一台 Mac 或 Windows 电脑和一个能访问飞书收件箱的账号。首次安装使用源码和配置向导。

1. **安装对应平台的环境。** 按 [macOS 安装手册](docs/setup-macos.md) 或 [Windows 10/11 安装手册](docs/setup-windows.md) 安装依赖。
2. **配置飞书。** 登录并授权当前账号，准备「录音收件箱」和「录音结果」两个文件夹，再将完整链接贴进配置向导。仅保存到本机时，结果文件夹可留空。
3. **试跑一条录音。** 新装可先选择「只转写」，上传一条 30 秒以上、人声清晰的录音，运行一次自检和手动处理。
4. **确认结果，开启后台。** 在飞书结果文件夹或本机 `output/minutes/` 找到文字稿后，再设置后台任务。需要时重新运行向导，即可接入本地或 API 纪要。

**辅助安装**。使用 AI 编程工具时，可以把 [AGENTS.md 部署说明](AGENTS.md) 和对应平台手册交给它。飞书扫码授权和模型 Key 输入由本人完成。

[下载当前源码 ZIP](https://github.com/chenmozhe008/shandian-transcribe/archive/refs/heads/master.zip) · [历史版本](https://github.com/chenmozhe008/shandian-transcribe/releases) · [项目更新记录](CHANGELOG.md)

## 日常使用

- **iPhone**。语音备忘录录完后存到「文件」，在飞书「录音收件箱」选择上传文件。
- **Android**。打开飞书收件箱，通过系统文件选择器上传已有录音。
- **电脑**。把文件拖进飞书收件箱。默认接受 WAV、MP3、M4A、AAC、MP4 和 MOV。

后台默认每 3 分钟检查一次。文件移入「已接收原始音频」时表示电脑已接手。稿件完成后，可在飞书「录音结果」或本地输出目录查看。[详细上传与状态说明](docs/upload-from-phone.md)

## 实测

| 处理阶段 | 测试结果 |
| --- | --- |
| **本地转写** | Apple M2 上，150 秒中文多人录音默认用 48.8 秒，开启可选加速后约 22–23 秒。计时到文字稿生成。 |
| **本地纪要** | 3 条约 20–24 分钟中文会议，已加载的 Qwen3 4B Instruct 从文字稿出草稿，分别用时 3 分 24 秒、4 分 42 秒和 4 分 53 秒。 |

[转写速度与说话人实测](docs/local-transcription.md) · [本地与 API 纪要的速度、费用和质量](docs/summary-benchmark.md)

## 完整文档

| 需要做什么 | 文档 |
| --- | --- |
| 安装或更新 | [macOS](docs/setup-macos.md) · [Windows 10/11](docs/setup-windows.md) · [飞书授权与文件夹配置](docs/setup-feishu-app.md) |
| 上传或查看成品 | [手机与电脑上传](docs/upload-from-phone.md) · [文字稿示例](examples/sample-transcript.txt) · [纪要示例](examples/sample-minutes.md) |
| 配置纪要与转写 | [本地 Ollama](docs/setup-local-summary.md) · [API 纪要](docs/setup-api.md) · [模板和提示词](prompts/README.md) · [可选转写加速](docs/local-transcription.md) |
| 排查问题或参与开发 | [常见问题](docs/faq.md) · [故障排查](docs/troubleshooting.md) · [贡献与反馈](CONTRIBUTING.md) · [MIT 许可证](LICENSE) |
