# 飞书文件夹、账号授权和通知

闪电录音转写使用飞书云盘接收录音，并按配置归档文档和发送完成消息。本页适用于完成平台依赖安装后的首次授权，也可用于修复已有配置。

## 1. 准备文件夹

| 飞书云盘文件夹 | 作用 |
| --- | --- |
| **录音收件箱** | 存放手机或电脑上传的录音。电脑接收后，会尝试将文件移入同目录下的「已接收原始音频」。 |
| **录音结果** | 存放生成的文字稿和可选的纪要。仅需本地 Markdown 时，可在向导中将结果文件夹设为空。 |

打开需要配置的文件夹，从浏览器地址栏复制完整链接，例如 `https://your-team.feishu.cn/drive/folder/FOLDER_TOKEN`。运行对应平台安装指南的配置向导时，粘贴完整链接即可。

## 2. 授权当前账号

安装飞书 CLI 后运行：

```bash
lark-cli auth login --domain drive,docs --scope "im:message.send_as_user im:message"
lark-cli auth status --json
```

在浏览器或飞书中确认账号与操作权限。如果 CLI 提示尚未配置应用，先按照 [飞书 CLI 官方说明](https://github.com/larksuite/cli#configure--use) 运行 `lark-cli config init`。

确认登录账号可访问录音收件箱。如果启用文档回传，还需要能够在结果文件夹中创建文档。启用完成和失败通知时，确认账号获准发送飞书消息。

## 3. 设置通知

在 [macOS](setup-macos.md) 或 [Windows](setup-windows.md) 配置向导中，选择是否接收飞书通知。启用时，默认以当前授权账号向自己发送消息；选择关闭可只在飞书文档或本地查看结果。

如需验证消息权限，按平台指南运行 `setup_check.py --test-notification`。此操作会发出一条真实测试消息。

已有群机器人通知也可通过 `config.json` 中的 `feishu_notify_mode: webhook` 与 `feishu_notify_webhook` 继续使用。

## 高级配置

iPhone 快捷指令调用飞书文件上传 API 时，需要单独为自建应用申请上传权限并提供文件夹访问权限。[快捷指令说明](upload-from-phone.md#iphone-快捷指令高级)

## 授权和归档故障

- **文件下载失败**。重新检查 `drive,docs` 授权，并用同一账号打开收件箱验证权限。
- **消息发送失败**。检查 `im:message.send_as_user` 与 `im:message` 权限和当前登录账号。
- **结果未出现在飞书**。查看 `output/minutes/` 是否已有稿件，再核对结果文件夹链接及编辑权限。
