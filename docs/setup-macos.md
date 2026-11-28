# macOS 安装与首次运行

适用于 macOS 13 及以上。推荐 Apple Silicon 和 Python 3.11 或 3.12。下文以 Homebrew 的 Python 3.12 为例，所有命令在「终端」执行。

## 1. 安装依赖并获取源码

先安装 [Homebrew](https://brew.sh/)，再运行：

```bash
brew install git python@3.12 ffmpeg node
npm install -g @larksuite/cli
```

从 GitHub 获取源码。使用 Git 时：

```bash
git clone https://github.com/chenmozhe008/shandian-transcribe.git
cd shandian-transcribe
```

也可以[下载主分支源码 ZIP](https://github.com/chenmozhe008/shandian-transcribe/archive/refs/heads/master.zip)，解压后在终端进入包含 `scripts` 的文件夹。

在项目目录创建转写环境：

```bash
python3.12 -m venv asr-venv
./asr-venv/bin/python -m pip install --upgrade pip setuptools wheel
./asr-venv/bin/python -m pip install -r requirements/asr-macos.txt
```

首次处理录音时需要联网下载转写、语音检测和分人模型。后续任务会复用本机缓存。Intel Mac 的处理速度取决于硬件及兼容的 PyTorch 版本。

## 2. 准备飞书文件夹并授权

在飞书云盘创建「录音收件箱」和「录音结果」，分别用于存放源文件和生成文档。打开文件夹，复制浏览器地址栏中的完整链接，供下一步使用。

```bash
lark-cli auth login --domain drive,docs --scope "im:message.send_as_user im:message"
lark-cli auth status --json
```

在浏览器或飞书中完成登录确认。如果 CLI 提示尚未配置应用，按 [飞书 CLI 官方初始化说明](https://github.com/larksuite/cli#configure--use) 完成 `lark-cli config init`，再登录。[文件夹和授权详解](setup-feishu-app.md)

## 3. 运行配置向导

```bash
./asr-venv/bin/python scripts/setup.py
```

1. 分别粘贴收件箱和结果文件夹的完整链接。仅需本地 Markdown 时，结果文件夹输入 `-`。
2. 出稿方式选择 **只转写**，新安装按回车即可，无需模型 API Key。
3. 按需开启飞书完成通知。向导最后可直接运行环境自检。

## 4. 检查安装是否成功

配置完成后，可以上传一条短录音到飞书「录音收件箱」，再在项目目录的终端运行下列命令。向导已运行自检时，直接执行第二条。首次转写会按需下载模型。

```bash
./asr-venv/bin/python scripts/setup_check.py
./asr-venv/bin/python scripts/run.py
```

到项目的 `output/minutes/` 查看文字稿。配置了飞书回传时，文档还会出现在「录音结果」。

如需单独检查消息权限，可执行 `./asr-venv/bin/python scripts/setup_check.py --test-notification`。该命令会发送一条真实测试消息。

## 5. 开启后台处理

确认能正常出稿后，在项目目录运行：

```bash
mkdir -p logs ~/Library/LaunchAgents
sed "s|/path/to/recording-inbox|$(pwd)|g" launchd/com.example.recording-inbox.plist \
  > ~/Library/LaunchAgents/com.example.recording-inbox.plist
launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.example.recording-inbox.plist
```

后台任务每 3 分钟检查一次。查看运行记录，或在任务已存在时重载：

```bash
launchctl print gui/$(id -u)/com.example.recording-inbox
tail -n 50 logs/run.err.log
```

需要重新加载现有任务时，先执行 `launchctl bootout gui/$(id -u)/com.example.recording-inbox`，再执行上面的 `launchctl bootstrap`。

## 后续使用

- [手机和电脑上传步骤](upload-from-phone.md)
- [Ollama 本地纪要](setup-local-summary.md) · [API 智能纪要](setup-api.md)
- [macOS 可选转写加速](https://chenmozhe008.github.io/shandian-transcribe/local-transcription/#macos-可选的-cpu-分人加速)
- [故障定位](troubleshooting.md)

通过 Git 安装的用户可在原目录执行 `git pull --ff-only`。旧克隆如需更新远程地址，可执行 `git remote set-url origin https://github.com/chenmozhe008/shandian-transcribe.git`。已有飞书配置与本地任务仍存放在原目录。

## 移除后台任务

```bash
launchctl bootout gui/$(id -u)/com.example.recording-inbox
rm ~/Library/LaunchAgents/com.example.recording-inbox.plist
```

此操作移除后台启动项。录音、文字稿和纪要文件可继续在原位置查看。
