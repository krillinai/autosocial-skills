# Multi-Platform Video Publisher Skill

## 简介

这是一个 Claude Code Skill，用于依次调用仓库中的上传脚本，将视频和元数据填写到小红书、抖音、快手、微信视频号的发布页面。最终发布动作必须由用户在浏览器中检查并手动完成。

## 安装

### 项目级安装（当前项目）

Skill 已经安装在项目的 `.claude/skills/multi-platform-publish/` 目录下，可以直接使用。

### 全局安装（所有项目）

要在任何 Claude Code 窗口中使用这个 skill：

```bash
# 复制到全局 skills 目录
cp -r .claude/skills/multi-platform-publish ~/.claude/skills/

# 验证安装
ls ~/.claude/skills/multi-platform-publish/
```

安装后可以在其他项目中触发这个 Skill，但执行时仍需能够访问本仓库的 Python 上传脚本。最简单的方式是在本仓库根目录中运行发布任务。

## 使用方法

### 方法 1: 直接对话触发

直接对 Claude 说：
- "发布视频到所有平台"
- "多平台发布"
- "上传视频到小红书和抖音"
- "发布视频"

Claude 会询问你视频路径、标题、描述、标签等信息，然后依次发布到指定平台。

### 方法 2: 使用 JSON 配置文件

1. 复制配置模板：
```bash
cp publish_config.example.json my_publish.json
```

2. 编辑配置文件，填入你的视频信息：
```json
{
  "video": "videos/my_video.mp4",
  "metadata": {
    "title": "我的视频标题",
    "description": "视频描述内容",
    "tags": "标签1,标签2,标签3"
  },
  "platforms": ["xhs", "douyin", "kuaishou", "wechat"]
}
```

3. 对 Claude 说：
```
使用 my_publish.json 发布视频
```

### 方法 3: 选择性发布

只发布到部分平台：
```
发布视频到小红书和抖音
```

或在 JSON 配置中指定：
```json
{
  "platforms": ["xhs", "douyin"]
}
```

## 工作流程

1. **配置准备** - 收集视频信息和元数据
2. **配置验证** - 检查视频文件、Cookie 文件、Python 脚本
3. **平台准备循环** - 依次打开各平台、上传并填写内容
   - 小红书
   - 抖音
   - 快手
   - 微信视频号
4. **人工确认** - 用户检查并点击最终发布按钮
5. **生成报告** - 区分已确认、失败和跳过的平台

## 前置条件

在使用此 skill 前，请确保：

1. 已安装依赖：
```bash
pip install playwright
playwright install chromium
```

2. 已完成各平台登录：
```bash
python xhs_uploader.py login
python douyin_uploader.py login
python kuaishou_uploader.py login
python wechat_channels_uploader.py login
```

3. 项目包含必要的 Python 脚本：
   - `xhs_uploader.py`
   - `douyin_uploader.py`
   - `kuaishou_uploader.py`
   - `wechat_channels_uploader.py`

## 配置文件格式

```json
{
  "video": "视频文件路径（必填）",
  "metadata": {
    "title": "视频标题（必填，建议30字以内）",
    "description": "视频描述（必填）",
    "tags": "标签1,标签2,标签3（必填，逗号分隔）"
  },
  "platforms": ["xhs", "douyin", "kuaishou", "wechat"],
  "accounts": {
    "xhs": "cookiesFile/xhs_account.json（可选）",
    "douyin": "cookiesFile/douyin_account.json（可选）",
    "kuaishou": "cookiesFile/kuaishou_account.json（可选）",
    "wechat": "cookiesFile/wechat_account.json（可选）"
  }
}
```

## 注意事项

1. **默认发布顺序**：小红书 → 抖音 → 快手 → 微信视频号
2. **人工确认必需**：每个平台都需要用户检查内容并手动点击最终发布按钮
3. **错误不中断**：某平台失败不影响其他平台发布
4. **Cookie 管理**：确保各平台 Cookie 有效，过期需重新登录
5. **视频格式**：建议先使用 MP4；实际格式、大小和分辨率限制以平台当前页面为准
6. **标签限制**：
   - 抖音：最多 5 个标签
   - 快手：最多 3 个标签
   - 小红书、微信：以平台当前页面为准

## 使用示例

### 示例 1: 交互式发布

```
用户: 发布视频到所有平台
Claude: 好的，请提供以下信息...
```

### 示例 2: 使用配置文件

```
用户: 使用 publish_config.json 发布视频
Claude: [读取配置] [显示摘要] [执行发布]
```

### 示例 3: 选择性发布

```
用户: 只发布到小红书和抖音
Claude: [收集配置] [只发布到指定平台]
```

## 故障排除

### Cookie 过期
如果提示 Cookie 过期，重新登录对应平台：
```bash
python xhs_uploader.py login
python douyin_uploader.py login
python kuaishou_uploader.py login
python wechat_channels_uploader.py login
```

### 视频文件不存在
检查视频文件路径是否正确，使用绝对路径或相对于项目根目录的路径。

### 上传超时
网络问题导致超时，可以稍后单独重试失败的平台：
```bash
python {platform}_uploader.py upload --video "video.mp4" --metadata metadata.json
```

### 脚本文件不存在
确保项目包含所有必要的 Python 上传脚本。

## 文件结构

```
.claude/skills/multi-platform-publish/
├── SKILL.md                  # Skill 定义文件（核心）
└── README.md                 # 本文件（使用说明）

项目根目录/
├── publish_config.example.json  # 配置模板
├── xhs_uploader.py              # 小红书上传脚本
├── douyin_uploader.py           # 抖音上传脚本
├── kuaishou_uploader.py         # 快手上传脚本
├── wechat_channels_uploader.py  # 微信视频号上传脚本
└── cookiesFile/                 # Cookie 存储目录
```

## 高级用法

### 批量发布多个视频

创建多个配置文件，然后依次发布：
```bash
# 创建配置文件
cp publish_config.example.json video1.json
cp publish_config.example.json video2.json

# 编辑配置文件...

# 依次发布
# 对 Claude 说："使用 video1.json 发布视频"
# 完成后："使用 video2.json 发布视频"
```

### 多账号管理

在配置文件中指定不同的 Cookie 文件：
```json
{
  "accounts": {
    "xhs": "cookiesFile/xhs_account1.json",
    "douyin": "cookiesFile/douyin_account1.json"
  }
}
```

## 贡献

欢迎提交改进建议和 bug 报告！

## 许可证

MIT License
