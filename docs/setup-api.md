# 模型 API 与 Key 安全说明

在向导里选「3 API 智能纪要」时使用本页。默认的「只转写」和 [Ollama 本地 AI 纪要](setup-local-summary.md) 都无需模型 API Key。

## 默认模型

新装默认只转写。选用 API 纪要后，默认请求 `deepseek-flash`。也可在 `config.json` 中设置 `summary_model`，例如 `deepseek-v4-pro`。调用费用以所选模型、服务商和实际 token 用量为准。[DeepSeek 官方模型与价格](https://api-docs.deepseek.com/zh-cn/quick_start/pricing)

可以先看 [20 分钟会议的纪要耗时与成本对照](summary-benchmark.md)，再决定使用 API 或本地模型。

## 申请步骤

1. 打开 [DeepSeek 开放平台](https://platform.deepseek.com/)。
2. 注册并按平台要求完成必要的账号验证。
3. 在控制台创建 API Key。Key 通常只完整显示一次，立即保存到密码管理器。
4. 如账户没有可用余额，到平台充值页面按实际使用量充值。不要依赖教程里的固定最低金额。
5. 回到项目运行 `python scripts/setup.py`，在安全输入提示中粘贴 Key。

官方入口：

- [第一次 API 调用](https://api-docs.deepseek.com/)
- [模型与价格](https://api-docs.deepseek.com/quick_start/pricing)
- [错误码](https://api-docs.deepseek.com/quick_start/error_codes)

模型名称和价格会变化。仓库当前默认使用 `deepseek-flash`，升级时先核对官方文档。

## 思考模式与输出上限（DeepSeek）

`deepseek-flash` 服务端默认开启高强度思考，思考过程与纪要正文会共用 `summary_max_tokens`。为兼顾纪要结构化质量、速度与成本，本项目对 DeepSeek 模型默认设置：

- `summary_thinking`：默认 `"enabled"`；如果追求最快速度和最低费用，可在 `config.json` 中改为 `"disabled"`。
- `summary_reasoning_effort`：默认 `"low"`（常规会议够用且比默认 `high` 省费提速）；特别长或复杂的多人会议可改为 `"high"`。
- `summary_max_tokens`：默认 `16000`（上限不会额外计费，可避免思考链吃光额度导致截断）。

> 注：本项目的语音转写仍默认走本地 FunASR（免费、不限时长、带说话人分离与时间戳）；DeepSeek 独立 ASR API 虽然单价低，但单文件限制 120 秒 / 8 MiB 且不含说话人分离，不适合直接整段替代长会议本地转写。

## Key 存在哪里？

向导把 Key 写进项目根目录 `.env`：

```text
DEEPSEEK_API_KEY=YOUR_API_KEY
```

`.env` 已被 `.gitignore` 排除。不要把真实 Key：

- 写进 `config.json`；
- 粘贴到聊天窗口或发给他人；
- 放进截图或录屏；
- 提交到 GitHub；
- 发到 Issue 或日志附件。

## 使用其他模型服务

项目不绑定 DeepSeek。只要服务商兼容 OpenAI Chat Completions 接口，就可以使用自己的 API Key。需要修改三个字段：

- `summary_api_base`：服务商的 API 基础地址；
- `summary_model`：模型名称；
- `summary_api_key_env`：本机环境变量名。

Key 仍然只写进 `.env`，不要直接写进 `config.json`。

## 手工配置示例

不使用向导时，自己创建 `.env`，再在 `config.json` 填：

```json
{
  "summary_enabled": true,
  "summary_provider": "api",
  "summary_api_base": "https://api.deepseek.com",
  "summary_model": "deepseek-flash",
  "summary_api_key_env": "DEEPSEEK_API_KEY"
}
```

使用其他兼容接口时，修改 API 地址、模型名和 Key 环境变量名即可，程序会请求 `<summary_api_base>/chat/completions`。

## 常见错误

| 错误 | 含义 | 处理 |
|---|---|---|
| 401 / 403 | Key 无效或没有权限 | 重新创建 Key，检查是否复制完整 |
| 402 | 余额不足 | 到开放平台检查余额 |
| 429 | 请求过快或受限 | 稍后重试，避免同时提交大量录音 |
| 500 / 503 | 服务端异常或过载 | 后台会重试，稍后再看 |
| API 纪要未写完 | 达到生成上限或模型上下文限制 | 默认上限为 16,000 token（DeepSeek 思考链与正文共用此上限）。确认服务商支持后，可在 `config.json` 中调高 `summary_max_tokens`，或将 `summary_thinking` 设为 `"disabled"`。如果输入超出模型上下文，将录音拆成较短的文件。 |

API 报告截断时，任务会保留 `data/tasks/<任务目录>/transcript.txt`，并停在 `minutes_failed`。调整输出上限后，在项目目录用安装时的虚拟环境 Python 运行下面的命令，将 `任务目录名` 换成日志里显示的实际目录名：

```text
python scripts/minutes.py "data/tasks/任务目录名"
```

macOS 上将 `python` 换成 `./asr-venv/bin/python`，Windows 上换成 `.\asr-venv\Scripts\python.exe`。重试成功后，下一轮后台会发布结果，也可以手动运行 `scripts/run.py`。
