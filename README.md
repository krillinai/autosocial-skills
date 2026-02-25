# Auto Social - 自动化社交媒体视频上传工具

<div align="center">

[![Python Version](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Playwright](https://img.shields.io/badge/playwright-1.40+-orange.svg)](https://playwright.dev/)

**一键上传视频到小红书、抖音、快手、微信视频号**

[功能特性](#功能特性) • [快速开始](#快速开始) • [使用指南](#使用指南) • [常见问题](#常见问题)

</div>

---

## 📖 简介

Auto Social 是一个基于 Playwright 的自动化视频上传工具，支持一键将视频发布到国内主流短视频平台。

### 支持平台

- 🔴 **小红书** (Xiaohongshu / RED)
- 🎵 **抖音** (Douyin / TikTok China)
- ⚡ **快手** (Kuaishou / Kwai)
- 💬 **微信视频号** (WeChat Channels)

### 关键词

`小红书上传` `抖音上传` `快手上传` `视频号上传` `自动化发布` `短视频工具` `社交媒体` `内容分发` `Xiaohongshu` `Douyin` `Kuaishou` `WeChat Channels` `Video Upload` `Social Media Automation` `Content Distribution` `Python Automation` `Playwright`

---

## ✨ 功能特性

- ✅ **统一接口** - 四个平台使用相同的命令行参数
- ✅ **自动登录** - Cookie 持久化，登录一次长期有效
- ✅ **智能填充** - 自动填充标题、描述、标签
- ✅ **元数据支持** - 支持从 JSON 文件批量读取
- ✅ **安全可靠** - 手动确认发布，避免误操作
- ✅ **封面处理** - 抖音自动选择推荐封面
- ✅ **实时反馈** - 详细的上传进度提示

---

## 🚀 快速开始

### 环境要求

- Python 3.8+
- Playwright
- 支持的操作系统：Windows / macOS / Linux

### 安装步骤

1. **克隆项目**

```bash
git clone https://github.com/yourusername/auto_social.git
cd auto_social
```

2. **安装依赖**

```bash
pip install playwright
playwright install chromium
```

3. **配置环境**

创建 `conf.py` 文件（可选）：

```python
from pathlib import Path

BASE_DIR = Path(__file__).parent
LOCAL_CHROME_PATH = None  # 或指定 Chrome 路径
```

---

## 📚 使用指南

### 🚀 快速开始：使用 Claude Code Skill（推荐）

如果你使用 Claude Code，可以通过 skill 一键发布到所有平台：

1. **安装 skill 到全局**（可选，让所有项目都能使用）
   ```bash
   cp -r .claude/skills/multi-platform-publish ~/.claude/skills/
   ```

2. **准备配置文件**
   ```bash
   cp publish_config.example.json my_publish.json
   # 编辑 my_publish.json，填入你的视频信息
   ```

3. **对 Claude 说**
   ```
   使用 my_publish.json 发布视频
   ```

Claude 会自动依次发布到所有平台，并生成发布报告。

详细说明请查看 [Skill 使用文档](.claude/skills/multi-platform-publish/README.md)。

---

### 基本用法

每个平台的使用方式完全一致，分为两步：**登录** 和 **上传**。

#### 1. 登录平台

首次使用需要先登录，Cookie 会自动保存。

```bash
# 小红书登录
python xhs_uploader.py login

# 抖音登录
python douyin_uploader.py login

# 快手登录
python kuaishou_uploader.py login

# 微信视频号登录
python wechat_channels_uploader.py login
```

登录步骤：
1. 脚本会打开浏览器
2. 使用手机扫码或账号密码登录
3. 登录成功后，在 Playwright 调试器中点击【继续】按钮
4. Cookie 自动保存到 `cookiesFile/` 目录

#### 2. 上传视频

**方式一：使用命令行参数**

```bash
python xhs_uploader.py upload \
  --video "视频.mp4" \
  --title "视频标题" \
  --desc "视频描述" \
  --tags "标签1,标签2,标签3"
```

**方式二：使用元数据文件（推荐）**

创建 `metadata.json`：

```json
{
  "title": "7分钟就能赶走脑雾",
  "description": "感觉大脑迟钝、分心或精神疲惫？这个7分钟的简单方法能帮你快速消除脑雾，恢复专注力。",
  "tags": "脑雾,专注力,神经科学,心理技巧,效率提升"
}
```

然后运行：

```bash
python xhs_uploader.py upload --video "视频.mp4" --metadata metadata.json
```

---

## 🎯 平台特性

### 小红书 (xhs_uploader.py)

- 支持标题、描述、标签
- 自动检测上传完成
- 手动确认发布

```bash
# 登录
python xhs_uploader.py login

# 上传
python xhs_uploader.py upload --video video.mp4 --metadata metadata.json
```

### 抖音 (douyin_uploader.py)

- 标题（30字限制）+ 描述 + 话题标签（最多5个）
- 自动选择推荐封面
- 支持两种版本的发布页面

```bash
# 登录
python douyin_uploader.py login

# 上传
python douyin_uploader.py upload --video video.mp4 --metadata metadata.json
```

### 快手 (kuaishou_uploader.py)

- 标题 + 描述 + 话题标签（最多3个）
- 所有内容填充在同一个描述框
- 自动检测上传完成

```bash
# 登录
python kuaishou_uploader.py login

# 上传
python kuaishou_uploader.py upload --video video.mp4 --metadata metadata.json
```

### 微信视频号 (wechat_channels_uploader.py)

- 描述 + 话题标签（建议3个）+ 短标题（6-16字符）
- 自动格式化短标题
- 微信扫码登录

```bash
# 登录
python wechat_channels_uploader.py login

# 上传
python wechat_channels_uploader.py upload --video video.mp4 --metadata metadata.json
```

---

## 📋 命令行参数

| 参数 | 说明 | 必填 | 示例 |
|------|------|------|------|
| `action` | 操作类型 | ✅ | `login` 或 `upload` |
| `--video` | 视频文件路径 | upload时必填 | `video.mp4` |
| `--title` | 视频标题 | 可选 | `"我的视频标题"` |
| `--desc` | 视频描述 | 可选 | `"视频描述内容"` |
| `--tags` | 标签（逗号分隔） | 可选 | `"标签1,标签2,标签3"` |
| `--metadata` | 元数据JSON文件 | 可选 | `metadata.json` |
| `--account` | Cookie文件路径 | 可选 | 默认自动生成 |

---

## 🔧 高级用法

### 批量上传

创建批量上传脚本 `batch_upload.sh`：

```bash
#!/bin/bash

# 定义视频列表
videos=(
  "video1.mp4"
  "video2.mp4"
  "video3.mp4"
)

# 批量上传到小红书
for video in "${videos[@]}"; do
  python xhs_uploader.py upload --video "$video" --metadata "${video%.mp4}.json"
done
```

### 多账号管理

使用 `--account` 参数指定不同的 Cookie 文件：

```bash
# 账号1
python xhs_uploader.py upload --video video.mp4 --account account1.json --metadata metadata.json

# 账号2
python xhs_uploader.py upload --video video.mp4 --account account2.json --metadata metadata.json
```

### 自定义 Chrome 路径

修改 `conf.py`：

```python
LOCAL_CHROME_PATH = "/path/to/chrome"  # Windows: "C:/Program Files/Google/Chrome/Application/chrome.exe"
```

---

## ❓ 常见问题

### 1. 登录后 Cookie 失效怎么办？

重新运行登录命令：

```bash
python xhs_uploader.py login
```

### 2. 上传卡住不动？

- 检查网络连接
- 确认视频文件大小（建议 < 100MB）
- 查看浏览器是否有弹窗需要处理

### 3. 如何查看详细日志？

脚本会实时输出详细的上传进度，包括：
- 视频上传状态
- 内容填充进度
- 错误提示信息

### 4. 支持无头模式吗？

目前不支持无头模式（headless），因为需要人工确认发布内容。

### 5. 视频格式有要求吗？

支持常见视频格式（MP4、MOV、AVI 等），建议使用 MP4 格式以获得最佳兼容性。

---

## 🛡️ 安全说明

- ✅ Cookie 文件存储在本地 `cookiesFile/` 目录
- ✅ 不会自动点击发布按钮，需要人工确认
- ✅ 所有操作都在本地浏览器中完成
- ⚠️ 请妥善保管 Cookie 文件，不要泄露给他人

---

## 📝 项目结构

```
auto_social/
├── xhs_uploader.py              # 小红书上传脚本
├── douyin_uploader.py           # 抖音上传脚本
├── kuaishou_uploader.py         # 快手上传脚本
├── wechat_channels_uploader.py  # 微信视频号上传脚本
├── conf.py                      # 配置文件（可选）
├── cookiesFile/                 # Cookie 存储目录（自动生成）
├── README.md                    # 项目文档
└── LICENSE                      # 开源协议
```

---

## 🤝 贡献指南

欢迎提交 Issue 和 Pull Request！

1. Fork 本项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

---

## 📄 开源协议

本项目采用 [MIT License](LICENSE) 开源协议。

---

## ⚠️ 免责声明

本工具仅供学习和研究使用，请遵守各平台的服务条款和使用规范。使用本工具产生的任何后果由使用者自行承担。

---

## 🌟 Star History

如果这个项目对你有帮助，请给个 Star ⭐️

---

## 📮 联系方式

- 提交 Issue: [GitHub Issues](https://github.com/yourusername/auto_social/issues)
- 讨论交流: [GitHub Discussions](https://github.com/yourusername/auto_social/discussions)

---

<div align="center">

**[⬆ 回到顶部](#auto-social---自动化社交媒体视频上传工具)**

Made with ❤️ by Auto Social Team

</div>
