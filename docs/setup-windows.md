# Windows 10/11 安装与首次运行

适用于 64 位 Windows 10/11。先准备 [Git](https://git-scm.com/install/windows)、[Python](https://www.python.org/downloads/windows/) 3.11 或 3.12，以及带 npm 的 [Node.js](https://nodejs.org/en/download)。使用 PowerShell 或 Windows Terminal，先运行 `git --version`、`python --version` 和 `npm --version` 确认它们可用。

## 1. 获取源码并安装依赖

```powershell
git clone https://github.com/chenmozhe008/shandian-transcribe.git
cd shandian-transcribe
npm install -g @larksuite/cli
python -m venv asr-venv
.\asr-venv\Scripts\python.exe -m pip install --upgrade pip setuptools wheel
.\asr-venv\Scripts\python.exe -m pip install -r requirements\asr-windows.txt
```

Windows 依赖包含 `imageio-ffmpeg`。首次转写时需要联网下载模型，后续会复用缓存。依赖下载或安装失败时，可先确认终端使用的是 64 位 Python 3.11 或 3.12，再按 [故障排查](troubleshooting.md) 处理。

## 2. 准备飞书文件夹并授权

在飞书云盘创建「录音收件箱」和「录音结果」，分别用于存放源文件和生成文档。打开文件夹并复制完整链接，供下一步使用。

```powershell
lark-cli auth login --domain drive,docs --scope "im:message.send_as_user im:message"
lark-cli auth status --json
```

在浏览器或飞书中完成登录确认。如果 CLI 提示尚未配置应用，按 [飞书 CLI 官方初始化说明](https://github.com/larksuite/cli#configure--use) 完成 `lark-cli config init`，再登录。终端找不到命令时，可用 `where.exe lark-cli.cmd` 检查路径。[文件夹和授权详解](setup-feishu-app.md)

## 3. 运行配置向导

```powershell
.\asr-venv\Scripts\python.exe scripts\setup.py
```

1. 粘贴收件箱和结果文件夹的完整链接。仅需本地 Markdown 时，结果文件夹输入 `-`。
2. 出稿方式选择 **只转写**，新安装按回车即可，无需模型 API Key。
3. 按需开启飞书完成通知。向导最后可直接运行环境自检。

## 4. 处理第一条录音

在收件箱上传一条 **30 秒以上、人声清晰**的录音。确认文件出现在飞书文件夹，再运行以下命令。如果向导已完成自检，可直接执行第二条。

```powershell
.\asr-venv\Scripts\python.exe scripts\setup_check.py
.\asr-venv\Scripts\python.exe scripts\run.py
```

在项目的 `output\minutes\` 查看生成的文字稿。配置了结果文件夹时，飞书中也会出现对应文档。配置了通知时，处理完成会收到消息。需要排查时，可查看 `data\tasks\<录音>\status.json`。

如需单独检查消息权限，可执行 `.\asr-venv\Scripts\python.exe scripts\setup_check.py --test-notification`。该命令会发送一条真实测试消息。

## 5. 开启后台处理

确认文字稿已生成，再双击项目下的 `windows\setup_scheduled_task.bat`。安装后每 3 分钟运行一次。用以下命令查看任务和错误日志：

```powershell
schtasks /query /tn "recording-inbox"
Get-Content logs\run.err.log -Tail 50
```

后台任务找不到飞书 CLI 时，用 `where.exe lark-cli.cmd` 获取路径，并在 `config.json` 的 `executables.lark_cli` 填入对应路径。也可以检查 [故障排查](troubleshooting.md)。

## 后续使用

- [手机和电脑上传步骤](upload-from-phone.md)
- [Ollama 本地纪要](setup-local-summary.md) · [API 智能纪要](setup-api.md)
- [更新记录](../CHANGELOG.md)

通过 Git 安装的用户可在原目录执行 `git pull --ff-only`。旧克隆如需更新远程地址，可执行 `git remote set-url origin https://github.com/chenmozhe008/shandian-transcribe.git`。已有配置与本地任务仍存放在原目录。

## 移除后台任务

双击 `windows\remove_scheduled_task.bat`，移除任务计划。录音、文字稿和纪要文件可继续在原位置查看。
