# AutoSocial Skills

使用 Playwright 辅助将本地视频上传到小红书、抖音、快手和微信视频号，并自动填写标题、描述与标签。工具会在可见浏览器中运行，最终发布动作由用户检查后手动完成。

[![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Playwright](https://img.shields.io/badge/Playwright-1.40%2B-2EAD33?logo=playwright&logoColor=white)](https://playwright.dev/python/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

## 支持平台

| 平台 | 脚本 | 自动完成 | 用户完成 |
| --- | --- | --- | --- |
| 小红书 | `xhs_uploader.py` | 上传视频、填写标题/描述/标签 | 检查内容并点击发布 |
| 抖音 | `douyin_uploader.py` | 上传视频、填写内容、尝试选择推荐封面 | 检查内容并点击发布 |
| 快手 | `kuaishou_uploader.py` | 上传视频、填写描述与标签 | 检查内容并点击发布 |
| 微信视频号 | `wechat_channels_uploader.py` | 上传视频、填写描述/标签/短标题 | 检查内容并点击发表 |

平台页面经常更新，选择器可能随平台改版失效。首次使用或脚本更新后，建议先用非重要内容进行验证。

## 工作方式

每个平台都分为两步：

1. `login` 打开平台登录页，由用户完成扫码或账号登录，再保存本地浏览器状态。
2. `upload` 使用已保存的登录状态打开发布页，上传视频并填写元数据，停在最终发布按钮前等待用户确认。

Cookie 和其他登录状态只保存在本机的 `cookiesFile/` 目录。该目录已被 Git 忽略，不要手动提交或分享其中的文件。

## 安装

### 环境要求

- Python 3.8 或更高版本
- Windows、macOS 或带图形桌面环境的 Linux
- 可以访问对应平台创作者后台的账号和网络环境

### 安装步骤

```bash
git clone https://github.com/krillinai/autosocial-skills.git
cd autosocial-skills

python3 -m venv .venv
source .venv/bin/activate  # Windows PowerShell: .venv\Scripts\Activate.ps1

python -m pip install -r requirements.txt
python -m playwright install chromium
```

如果 Playwright 自带 Chromium 无法正常登录，可以在 [`conf.py`](conf.py) 中设置本机 Chrome 路径。

## 快速开始

以下示例使用小红书，其他平台的命令结构相同。

### 1. 登录并保存状态

```bash
python xhs_uploader.py login
```

浏览器打开后：

1. 完成扫码或账号登录。
2. 确认已经进入创作者后台。
3. 在 Playwright 调试器中点击继续。
4. 登录状态保存到 `cookiesFile/xhs_account.json`。

### 2. 准备视频元数据

```bash
cp metadata_example.json metadata.json
```

`metadata.json` 格式：

```json
{
  "title": "视频标题",
  "description": "视频描述",
  "tags": "标签1,标签2,标签3"
}
```

### 3. 上传并填写内容

```bash
python xhs_uploader.py upload \
  --video "/absolute/path/to/video.mp4" \
  --metadata metadata.json
```

脚本填充完成后会暂停。请在浏览器中检查封面、标题、正文、标签和平台提示，再手动点击发布。完成后回到 Playwright 调试器点击继续，让脚本保存最新登录状态并退出。

## 平台命令

| 平台 | 登录 | 上传 |
| --- | --- | --- |
| 小红书 | `python xhs_uploader.py login` | `python xhs_uploader.py upload --video video.mp4 --metadata metadata.json` |
| 抖音 | `python douyin_uploader.py login` | `python douyin_uploader.py upload --video video.mp4 --metadata metadata.json` |
| 快手 | `python kuaishou_uploader.py login` | `python kuaishou_uploader.py upload --video video.mp4 --metadata metadata.json` |
| 微信视频号 | `python wechat_channels_uploader.py login` | `python wechat_channels_uploader.py upload --video video.mp4 --metadata metadata.json` |

## 命令行参数

四个平台使用相同的基础参数：

| 参数 | 说明 | 必填 |
| --- | --- | --- |
| `action` | `login` 或 `upload` | 是 |
| `--video` | 本地视频路径 | `upload` 时必填 |
| `--title` | 视频标题 | 否 |
| `--desc` | 视频描述 | 否 |
| `--tags` | 以英文逗号分隔的标签 | 否 |
| `--metadata` | 包含标题、描述和标签的 JSON 文件 | 否 |
| `--account` | 登录状态文件路径 | 否 |

可以不用元数据文件，直接传入内容：

```bash
python douyin_uploader.py upload \
  --video video.mp4 \
  --title "视频标题" \
  --desc "视频描述" \
  --tags "标签1,标签2,标签3"
```

如果同时提供 `--metadata` 和单独的文案参数，脚本会使用元数据文件中的对应内容。

## 多账号

通过 `--account` 为同一平台保存不同登录状态：

```bash
python xhs_uploader.py login --account cookiesFile/xhs_brand_a.json

python xhs_uploader.py upload \
  --account cookiesFile/xhs_brand_a.json \
  --video video.mp4 \
  --metadata metadata.json
```

建议使用能识别平台和账号用途的文件名。不要分享账号状态文件。

## 使用 Agent Skill

仓库包含 Claude Code Skill：`.claude/skills/multi-platform-publish/`。它负责读取配置、检查文件并依次调用各平台脚本，仍然需要用户在每个平台完成最终发布确认。

### 安装

在仓库根目录运行：

```bash
bash install_skill.sh
```

Windows：

```bat
install_skill.bat
```

### 配置

```bash
cp publish_config.example.json my_publish.json
```

```json
{
  "video": "videos/demo.mp4",
  "metadata": {
    "title": "视频标题",
    "description": "视频描述",
    "tags": "标签1,标签2,标签3"
  },
  "platforms": ["xhs", "douyin"],
  "accounts": {
    "xhs": "cookiesFile/xhs_account.json",
    "douyin": "cookiesFile/douyin_account.json"
  }
}
```

然后在 Claude Code 中明确调用：

```text
使用 multi-platform-publish Skill，读取 my_publish.json，检查配置后依次准备发布。
```

`publish_config.example.json` 是 Agent 工作流的输入，不是上传脚本本身支持的命令行参数。各上传脚本接受的是 `--video`、`--metadata` 和 `--account` 等参数。

更多说明见 [`QUICKSTART.md`](QUICKSTART.md) 和 [Skill 文档](.claude/skills/multi-platform-publish/README.md)。

## 安全边界

- 最终发布按钮必须由用户点击，脚本不会代替用户完成发布决定。
- 登录状态文件可能包含敏感会话信息，应按凭证管理。
- 运行前检查目标账号、视频、文案、标签、封面和可见范围。
- 不要在不清楚平台规则或未获得内容授权时批量上传。
- 本项目不会绕过验证码、平台权限或账号安全检查。

## 常见问题

### 提示 Cookie 文件不存在

先执行对应平台的登录命令。如果使用了自定义 `--account`，登录和上传必须使用同一路径。

### 登录状态已经过期

重新执行 `login`。平台可能因为会话过期、账号安全检查或环境变化要求再次登录。

### 页面打开了，但找不到输入框或上传按钮

平台页面可能已经改版。先确认账号具备发布权限和页面没有弹窗，再提交 Issue，并附上平台、失败步骤、终端错误信息和页面变化描述。请勿上传 Cookie、手机号、账号名或包含个人信息的截图。

### 上传后脚本一直没有退出

脚本正在等待人工检查。发布或取消后，在 Playwright 调试器中点击继续。

### 可以在服务器无头运行吗

当前实现固定使用可见浏览器，并依赖人工登录和发布确认，不适合无人值守的无头服务器。

### 支持哪些视频格式和大小

脚本本身不校验平台格式和大小限制，最终可用范围以各平台当前创作者后台提示为准。建议先使用平台普遍支持的 MP4 文件验证流程。

## 项目结构

```text
autosocial-skills/
├── .claude/skills/multi-platform-publish/  # Claude Code Skill
├── conf.py                                 # 浏览器路径配置
├── *_uploader.py                           # 各平台上传脚本
├── metadata_example.json                   # 单平台元数据示例
├── publish_config.example.json             # Agent 多平台配置示例
├── requirements.txt
├── QUICKSTART.md
└── README.md
```

## 已知限制

- 依赖平台网页结构，平台更新后可能需要调整选择器。
- 不会自动验证发布后的公开页面或生成发布链接。
- 不提供定时发布、队列管理、重试队列或并发批量发布服务。
- 不保证所有账号、地区、灰度版本或平台页面变体都能使用。
- Agent 多平台流程依赖宿主 Agent 正确读取配置并调用脚本，不是独立的 Python 编排器。

## 贡献

欢迎通过 [Issues](https://github.com/krillinai/autosocial-skills/issues) 报告平台改版或提出改进，也欢迎提交 Pull Request。修复平台选择器时，请说明账号页面版本、复现步骤和验证范围，不要提交任何登录状态文件。

## 许可证与免责声明

本项目采用 [MIT License](LICENSE)。项目用于辅助用户操作其有权使用的平台账号，不代表任何平台官方工具。使用者应自行确认内容权利、账号权限及平台规则，并对最终发布动作负责。
