---
layout: default
title: FunASR 本地转写、说话人区分与性能实测
description: 闪电录音转写的 SenseVoice、FSMN-VAD、CAM++ 和 ONNX Runtime 如何处理中文多人录音，以及可核验的实测数据、任务恢复和隐私边界。
permalink: /local-transcription/
last_modified_at: 2026-11-28
---

# FunASR 本地转写、说话人区分与性能实测

闪电录音转写把录完的会议、访谈和课程音频转成带时间戳的文字稿。电脑从飞书云盘取文件，在 macOS 或 Windows 上运行 FunASR；配置纪要服务后，文字稿再用于生成纪要。

## 转写如何运行

| 环节 | 实现 |
| --- | --- |
| 接收录音 | 默认每 3 分钟检查飞书收件箱。下载成功后创建本地任务包，按飞书文件标识记录已接收文件。 |
| 检出人声与识别 | FSMN-VAD 检出语音区间，SenseVoiceSmall 在本机识别。新装依赖基线为 FunASR 1.3.10、ModelScope 1.37.1。 |
| 说话人区分 | CAM++ 提取语音片段的声纹向量，由 FunASR 聚类并给段落分配编号。标签表示该任务内的不同声音，重叠发言、短插话和远距离拾音可能影响归属。 |
| 加速与回退 | 正常路径省去独立的 Python 导入进程和提前转 WAV。可选的 ONNX Runtime 使用同权重的 FP32 CAM++，首批向量与 PyTorch 对照。缺依赖、缺权重、对照不符或推理失败时使用 PyTorch。 |
| 本地产物 | 人读的 `transcript.txt` 与机器读的 `transcript.json`，包含段落时间、说话人标签和文本。可配置 whisper.cpp 作为转写后备，其输出使用单一说话人标签。 |
| 纪要和恢复 | 意外退出后按 `status.json` 回到未完成的阶段。启用纪要后，可在本机用 Ollama 整理，或调用 OpenAI Chat Completions 兼容 API。飞书发布按文档分别记录进度，通知失败时可单独重试。 |

相关源码见 [转写入口及回退](https://github.com/chenmozhe008/shandian-transcribe/blob/master/scripts/transcribe.py)、[FunASR 工作进程](https://github.com/chenmozhe008/shandian-transcribe/blob/master/scripts/transcribe_funasr.py)、[任务调度与发布](https://github.com/chenmozhe008/shandian-transcribe/blob/master/scripts/run.py)。

## 真实多人中文会议实测

2026 年 11 月 28 日在 Apple M2 Mac 上，用同一段 150 秒 AISHELL-4 中文会议对比开源版更新前后的本地任务入口。取 `L_R004S01C01` 中 165–315 秒的单通道音频，输入为 16 kHz PCM WAV。模型已缓存，计时从任务转写入口到 `transcript_ready`，包括模型加载和稿件写入。

| 配置 | 用时 |
| --- | ---: |
| 更新前，默认配置 | 83.8 秒 |
| 更新后，默认配置 | 48.8 秒 |
| 更新后，ONNX CAM++，识别 1 线程、分人 4 线程 | 21.8 秒，复跑 22.7 秒 |
| 上述加速配置故意指定缺失的 ONNX 模型 | 30.2 秒，自动回退并生成文字稿 |

这四种配置的 TXT 和 JSON 逐字节一致，包括断句、时间戳和说话人标签。人工标注有 3 人，四种配置均输出 4 个标签，说明本样本仍有分人错误。配置、处理负载、音频和模型缓存都会影响耗时。飞书下载、轮询等待、纪要生成和回传不在计时内。三平台 CI 验证代码和模拟工作流，真机性能数据来自上述 Mac。

[AISHELL-4 公开语料](https://www.openslr.org/111/) · [加速改动 bcc56da](https://github.com/chenmozhe008/shandian-transcribe/commit/bcc56daebebddd2d8a5d31dffb209fa3a583f500) · [验证矩阵](https://github.com/chenmozhe008/shandian-transcribe/blob/master/docs/maintainers/validation.md)

## 开源转写引擎对照

用上述同一段 150 秒会议和 AISHELL-4 人工标注复核。表中分人错误率合计漏检、误检和错分，有重叠的发言也计入。按说话人归组字错率同时反映文字错误和说话人归属。两项越低越好。

| 转写和分人组合 | 本地耗时 | 标签数（人工标注 3） | 分人错误率 | 按说话人归组字错率 |
| --- | ---: | ---: | ---: | ---: |
| SenseVoice + CAM++，项目现有输出 | 默认 48.8 秒，可选加速 21.8–22.7 秒 | 4 | 25.63% | 47.90% |
| MOSS-Transcribe-Diarize 0.9B Q5 Metal | 62.9 秒 | 3 | 6.05% | 12.44% |
| SenseVoice + FluidAudio | 38.1 秒 | 2 | 30.81% | 63.36% |

这些是同一台 Mac 的分批测量。项目默认路径计入完整本地任务，MOSS 和 FluidAudio 试跑为各自原型的本地处理耗时。MOSS 在该会话的分人和识别得分更好，但慢于现有加速组合。FluidAudio 组合将两位发言者合并到同一个标签。需要更可靠的分人时，MOSS 值得补测更长的原音频。Qwen3-ASR 和 FireRedASR2S 可对照中文口音和中英混语，会议应用还需要接上分人并验证时间轴。

[MOSS 转写与分人](https://github.com/OpenMOSS/MOSS-Transcribe-Diarize) · [FluidAudio 分人](https://github.com/FluidInference/FluidAudio) · [Qwen3-ASR](https://github.com/QwenLM/Qwen3-ASR) · [FireRedASR2S](https://github.com/FireRedTeam/FireRedASR2S)

### Qwen3-ASR 纯识别试跑

同一段 150 秒会议另用 Apple M2、MLX Audio 0.6.8 和 Qwen3-ASR 0.6B 4-bit 试跑。权重已下载到外置盘，离线按约 30 秒分段识别。独立进程从启动到写出 JSON 用 34.5 秒，其中库报告推理阶段 10.3 秒。两次文本和分段一致，输出包含 5 个带时间的文本块，不含说话人标签。

以人工稿作参考，统一简繁和大小写并去掉标点、空白后，按顺序拼接文本的字差率为 16.30%，现有 SenseVoice + CAM++ 在同一口径下为 24.54%。这项分数只衡量文字。在这台 Mac 上，Qwen3-ASR 纯识别的 34.5 秒快于项目默认组合的 48.8 秒，但现有可选加速组合在约 22 秒内已完成转写和分人。评估换用 Qwen3-ASR 时还需测加入分人后的总耗时、准确率和长录音时间轴。

[MLX Audio 的 Qwen3-ASR 实现](https://github.com/Neywa-Labs/mlx-audio/blob/main/mlx_audio/stt/models/qwen3_asr/README.md) · [测试权重](https://huggingface.co/mlx-community/Qwen3-ASR-0.6B-4bit)

## macOS 可选的 CPU 分人加速

先按 macOS 指南完成普通转写，再选择这项优化。在项目目录执行以下配置。

在 ASR 虚拟环境安装 ONNX Runtime，并从 [sherpa-onnx 的 CAM++ 模型发布页](https://github.com/k2-fsa/sherpa-onnx/releases/tag/speaker-recongition-models) 下载 `3dspeaker_speech_campplus_sv_zh-cn_16k-common.onnx`。

```bash
./asr-venv/bin/python -m pip install onnxruntime
```

在配置向导完成后，将以下字段合并到 `config.json`。这里使用上文约 22–23 秒测试在 Apple M2 上采用的线程配置，模型路径相对于项目目录。

```json
{
  "local_asr": {
    "funasr_cpu_threads": 1,
    "funasr_speaker_cpu_threads": 4,
    "funasr_campplus_onnx_model": "models/3dspeaker_speech_campplus_sv_zh-cn_16k-common.onnx"
  }
}
```

线程数为 `0` 时使用运行库的默认设置。首批声纹会与 PyTorch 的结果核对，模型缺失、结果不匹配或推理失败时自动回退到 PyTorch。

## 安装、升级与数据去向

已有 Git 克隆可以用 `git pull --ff-only` 更新，继续使用原来的 `config.json` 和 ASR 虚拟环境。新装用户可按平台指南从 GitHub 主分支安装。可选的 ONNX 加速配置见上文。

音频上传至飞书云盘后，由处理电脑下载并在本机转写。选择[本地 AI 纪要](https://chenmozhe008.github.io/shandian-transcribe/setup-local-summary/)时，文字由本机 Ollama 处理。API 纪要将文字交给选定的模型服务。把 `summary_enabled` 设为 `false` 可跳过 LLM 调用，飞书接收与文档发布仍由对应配置决定。

[macOS 安装和加速](https://github.com/chenmozhe008/shandian-transcribe/blob/master/docs/setup-macos.md) · [Windows 安装](https://github.com/chenmozhe008/shandian-transcribe/blob/master/docs/setup-windows.md) · [项目常见问题](https://chenmozhe008.github.io/shandian-transcribe/faq/)
