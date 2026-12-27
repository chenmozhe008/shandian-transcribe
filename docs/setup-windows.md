# Windows 10/11 安装与首次运行

适用于 64 位 Windows 10/11。先安装 [Python](https://www.python.org/downloads/windows/) 3.11 或 3.12，以及带 npm 的 [Node.js](https://nodejs.org/en/download)。在 PowerShell 运行 `python --version` 和 `npm --version`，确认终端能找到它们。先别用 Python 3.13：部分转写依赖在 Windows 上缺少该版本的预编译包。

## 1. 获取源码并安装依赖

已安装 [Git](https://git-scm.com/install/windows) 时，可以克隆主分支：

```powershell
git clone https://github.com/chenmozhe008/shandian-transcribe.git
cd shandian-transcribe
```

也可以[下载主分支源码 ZIP](https://github.com/chenmozhe008/shandian-transcribe/archive/refs/heads/master.zip)，解压后在 PowerShell 进入包含 `scripts` 的文件夹。

在项目目录运行：

```powershell
npm install -g @larksuite/cli
python -m venv asr-venv
.\asr-venv\Scripts\python.exe -m pip install --upgrade pip setuptools wheel
.\asr-venv\Scripts\python.exe -m pip install --index-url https://download.pytorch.org/whl/cpu "torch==2.11.0+cpu" "torchaudio==2.11.0+cpu"
.\asr-venv\Scripts\python.exe -m pip install -r requirements\asr-windows.txt
```

Windows 依赖同时安装配套版本的 `torch` 和 `torchaudio`，不要单独升级其中一个。新用户先用默认环境验证首条录音。已有可用环境不必重装。

`imageio-ffmpeg` 自带 ffmpeg，不含 ffprobe。如需时长和转写速度统计，推荐另装完整的 [FFmpeg Windows 构建](https://ffmpeg.org/download.html#build-windows)，然后把 `ffmpeg.exe`、`ffprobe.exe` 的绝对路径分别填入 `config.json` 的 `executables.ffmpeg`、`executables.ffprobe`。首次转写时需要联网下载模型，后续会复用缓存。依赖下载或安装失败时，可先确认终端使用的是 64 位 Python 3.11 或 3.12，再按 [故障排查](troubleshooting.md) 处理。

## 2. 授权飞书账号

先用将来处理录音的飞书账号完成授权。首次配置可以让向导准备云盘文件夹，不用提前创建。

```powershell
lark-cli auth login --domain drive,docs --scope "im:message.send_as_user im:message"
lark-cli auth status --json
```

在浏览器或飞书中完成登录确认。如果 CLI 提示尚未配置应用，按 [飞书 CLI 官方初始化说明](https://github.com/larksuite/cli#configure--use) 完成 `lark-cli config init`（生成的授权链接约 1 小时内有效，建议及时点开确认），再登录。终端找不到命令时，可用 `where.exe lark-cli.cmd` 检查路径。[文件夹和授权详解](setup-feishu-app.md)

## 3. 运行配置向导

```powershell
.\asr-venv\Scripts\python.exe scripts\setup.py
```

1. 首次运行按回车，向导会在本人云盘「闪电录音转写」下准备收件箱、结果文件夹和使用说明。已有文件夹或仅需本地 Markdown 时走手动配置，粘贴收件箱链接，结果文件夹可输入 `-`。
2. 出稿方式选择 **只转写**，新安装按回车即可，无需模型 API Key。
3. 如果启用了 API 纪要且终端粘贴密钥无效，可以在本机用记事本编辑项目目录中的 `.env`，填入 `DEEPSEEK_API_KEY=你的密钥`。不要把密钥发到聊天或提交到仓库。
4. 按需开启飞书完成通知。向导最后可直接运行环境自检。

## 4. 检查安装是否成功

配置完成后，可以上传一条短录音到飞书「录音收件箱」，再在项目目录的PowerShell运行下列命令。向导已运行自检时，直接执行第二条。首次转写会按需下载模型。

```powershell
.\asr-venv\Scripts\python.exe scripts\setup_check.py
.\asr-venv\Scripts\python.exe scripts\run.py
```

到项目的 `output/minutes/` 查看文字稿。配置了飞书回传时，文档还会出现在「录音结果」。

如需单独检查消息权限，可执行 `.\asr-venv\Scripts\python.exe scripts\setup_check.py --test-notification`。该命令会发送一条真实测试消息。

## 5. 开启后台处理

确认文字稿已生成，再从项目目录运行安装命令。成功后每 3 分钟运行一次。第二条命令可核对任务是否存在。后台运行过至少一轮后，可以查看错误日志。

```powershell
.\windows\setup_scheduled_task.bat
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


## Windows NVIDIA GPU

有兼容的 NVIDIA 独显，推荐开启 GPU 加速。先用 CPU 跑通一条录音，再单独装 GPU 环境。不要覆盖 CPU 环境。以下示例用同版本的 PyTorch 与 torchaudio（CUDA 12.6）；先用 `nvidia-smi` 确认系统能识别 NVIDIA 显卡和驱动，驱动需支持所选 CUDA 版本。其他配置参照 [PyTorch 官方安装说明](https://pytorch.org/get-started/locally/)。

```powershell
nvidia-smi
python -m venv asr-venv-gpu
.\asr-venv-gpu\Scripts\python.exe -m pip install --upgrade pip
.\asr-venv-gpu\Scripts\python.exe -m pip install --index-url https://download.pytorch.org/whl/cu126 "torch==2.11.0+cu126" "torchaudio==2.11.0+cu126"
.\asr-venv-gpu\Scripts\python.exe -m pip install -r requirements\asr-common.txt imageio-ffmpeg
.\asr-venv-gpu\Scripts\python.exe -c "from funasr import AutoModel; import torch; print(torch.ones(1, device='cuda').device)"
```

最后一行应显示 `cuda:0`。这只验证依赖和显卡可用，还要把 `executables.funasr_python` 改为 `asr-venv-gpu\\Scripts\\python.exe`（JSON 内反斜杠要写两次），用同一段短录音重新试跑、核对文字稿与耗时。验证失败就改回 `asr-venv\\Scripts\\python.exe`。没有兼容的 NVIDIA 显卡就继续用 CPU；不套用 Mac 的线程配置。
