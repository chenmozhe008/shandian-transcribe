# 给 AI Agent 的部署手册

闪电录音转写（Shandian Transcribe）从飞书「录音收件箱」接收音频，在电脑上生成文字稿。纪要、飞书归档和消息通知由用户选择。

## 边界

- 不要把私有主系统的多维表、确认卡、任务分流或 iOS App 搬进来。
- 不要把 API Key、folder token、open_id、Webhook、个人路径或录音提交到 Git。
- 不要代替用户完成扫码、输入 Key、真实通知测试等需要本人确认的步骤。
- 先跑自检，再试录音，最后才安装后台任务。

## 先判断系统

- 先确认是在实际处理录音的电脑上运行。macOS 读 [macOS 安装手册](docs/setup-macos.md)，64 位 Windows 10/11 读 [Windows 安装手册](docs/setup-windows.md)。
- 使用现有源码目录或获取主分支源码。先检查项目、依赖和飞书授权是否已存在，再按对应手册完成缺失步骤。配置向导、自检和首次试跑使用平台手册中的虚拟环境 Python。

## 需要用户本人完成

1. 飞书扫码授权；
2. 提供「录音收件箱」的完整链接。要在飞书看稿时还需「录音结果」链接，也可在向导中输入 `-` 只出本地文件；
3. 新装首次试跑推荐选「1 只转写」。用户主动选择 API 纪要时，由本人在本机安全输入模型 Key；
4. 用手机或电脑上传自选的测试录音。仅在用户选择通知后启用该功能，经同意再单独发送真实测试消息。

## 验收

1. 按[第一条录音指南](docs/first-recording.md)跑自检，等用户上传一条 30–60 秒的清晰录音，再手动运行 `scripts/run.py`。
2. 确认 `status.json` 为 `published`，在 `output/minutes/` 打开文字稿，检查能读到内容和时间戳。启用飞书归档时，再验证飞书文档已创建。启用纪要时，额外确认第二份稿件。
3. 首次出稿后再开启用户要求的后台任务。向用户说明日常上传的文件夹、查看文字稿的位置以及处理电脑需要在线。

## 排错顺序

1. `python scripts/setup_check.py`
2. `logs/run.err.log`
3. `data/tasks/<录音>/status.json`
4. `docs/troubleshooting.md`

修改代码后运行：

```bash
python -m py_compile scripts/*.py run_launcher.py
python -m unittest discover -s tests -v
```
