# 录音收件箱的使用方式与同类工具

2026 年 11 月 28 日

| 工具 | 从哪里开始 | 对录音收件箱的启发 |
| --- | --- | --- |
| 飞书妙记 | 会议结束或上传音视频后得到转写和 AI 纪要。 | 保持已有的上传和文档入口，用户每天只做上传这一步。[飞书官方说明](https://www.feishu.cn/hc/en-US/articles/244959839578-generate-ai-notes-for-meetings) |
| Aiko | 打开或拖入录音文件，在设备上跑 Whisper。 | 首次成功可以从一条短录音开始，转写无需模型服务。[Aiko](https://sindresorhus.com/aiko) |
| MacWhisper | 使用本地转写，并可选 Ollama、LM Studio 等本地 AI 服务。 | 把文字识别与 AI 纪要拆开，让用户按设备能力逐步开启。[MacWhisper 官方帮助](https://docs.macwhisper.com/article/52-keeping-transcriptions-private) |
| Meetily | 开源本地会议助手，在电脑上录制和转写，纪要可接本地模型或 API。 | 本地和 API 都可以是长期使用方式，用户选择的是出稿方式。[Meetily 源码](https://github.com/Zackriya-Solutions/meetily) |

录音收件箱围绕已录好的手机音频。安装时先完成飞书授权和文件夹配置，选一次出稿方式，试跑成功后启动电脑端定时任务。日常使用保留「手机上传 → 桌面电脑处理 → 飞书文档和消息」。本地 AI 版使用已下载的 Qwen3 4B Instruct，云端服务作为可选分支。

对外使用 **录音收件箱**，英文仓库名保留 **recording-inbox**。中文名对应日常上传动作，页面标题加上「本地录音转文字、自动会议纪要」说明用途。名称和标题的发现效果需要后续看真实搜索与使用反馈。

## 原型验收

在 Apple M2 上使用 Ollama 0.40.19、Qwen3 4B Instruct 和现有 SenseVoice 工作流。用一段有已知任务负责人、预算和截止时间的测试文字稿检查了关键信息；同机用 150 秒 AISHELL-4 会议音频，走通从转写到两份本地 Markdown 的流程。真实会议稿中，模型仍有把建议写为决策和待办的情况，因此本地模式的纪要标为草稿。两次试跑未使用模型 API Key，飞书发送和 Windows 真机安装未在本轮重新验收。
