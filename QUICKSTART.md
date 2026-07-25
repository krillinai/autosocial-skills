# 快速开始

本指南帮助你完成一次单平台视频上传准备。脚本会上传并填写内容，最终发布按钮仍由你在浏览器中确认。

## 1. 安装

```bash
git clone https://github.com/krillinai/autosocial-skills.git
cd autosocial-skills

python3 -m venv .venv
source .venv/bin/activate  # Windows PowerShell: .venv\Scripts\Activate.ps1

python -m pip install -r requirements.txt
python -m playwright install chromium
```

## 2. 登录一个平台

以小红书为例：

```bash
python xhs_uploader.py login
```

完成扫码或账号登录，确认进入创作者后台，然后在 Playwright 调试器中点击继续。登录状态会保存到 `cookiesFile/xhs_account.json`。

其他平台：

```bash
python douyin_uploader.py login
python kuaishou_uploader.py login
python wechat_channels_uploader.py login
```

## 3. 准备元数据

```bash
cp metadata_example.json metadata.json
```

编辑 `metadata.json`：

```json
{
  "title": "视频标题",
  "description": "视频描述",
  "tags": "标签1,标签2,标签3"
}
```

## 4. 上传并检查

```bash
python xhs_uploader.py upload \
  --video "/absolute/path/to/video.mp4" \
  --metadata metadata.json
```

脚本暂停后：

1. 检查目标账号。
2. 检查视频、封面、标题、描述和标签。
3. 在平台页面手动发布或取消。
4. 回到 Playwright 调试器点击继续。

## 使用其他平台

将脚本名替换为：

```text
douyin_uploader.py
kuaishou_uploader.py
wechat_channels_uploader.py
```

## 使用多平台 Skill

安装 Claude Code Skill：

```bash
bash install_skill.sh
cp publish_config.example.json my_publish.json
```

编辑 `my_publish.json` 后，在 Claude Code 中输入：

```text
使用 multi-platform-publish Skill，读取 my_publish.json，检查配置后依次准备发布。
```

每个平台仍会分别打开浏览器，并等待你完成最终发布确认。

完整参数、多账号方式、安全说明和故障排查见 [`README.md`](README.md)。
