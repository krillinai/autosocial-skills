# Multi-Platform Publish Skill 快速使用指南

## 一分钟快速开始

### 1. 安装 Skill（可选，全局使用）

**Linux/macOS:**
```bash
bash install_skill.sh
```

**Windows:**
```cmd
install_skill.bat
```

### 2. 准备配置文件

```bash
cp publish_config.example.json my_video.json
```

编辑 `my_video.json`：
```json
{
  "video": "path/to/your/video.mp4",
  "metadata": {
    "title": "你的视频标题",
    "description": "你的视频描述",
    "tags": "标签1,标签2,标签3"
  }
}
```

### 3. 使用 Skill

在 Claude Code 中说：
```
使用 my_video.json 发布视频
```

就这么简单！Claude 会自动：
1. 验证配置
2. 依次发布到 4 个平台
3. 生成发布报告

## 前置条件

确保已完成各平台登录：
```bash
python xhs_uploader.py login
python douyin_uploader.py login
python kuaishou_uploader.py login
python wechat_channels_uploader.py login
```

## 常见用法

### 交互式发布
```
对 Claude 说: 发布视频到所有平台
```

### 选择性发布
```
对 Claude 说: 只发布到小红书和抖音
```

### 使用配置文件
```
对 Claude 说: 使用 config.json 发布视频
```

## 配置文件示例

**最简配置：**
```json
{
  "video": "video.mp4",
  "metadata": {
    "title": "标题",
    "description": "描述",
    "tags": "标签1,标签2"
  }
}
```

**完整配置：**
```json
{
  "video": "videos/demo.mp4",
  "metadata": {
    "title": "7分钟赶走脑雾",
    "description": "感觉大脑迟钝、分心或精神疲惫？这个视频教你科学方法快速恢复专注力。",
    "tags": "脑雾,专注力,神经科学,心理技巧,效率提升"
  },
  "platforms": ["xhs", "douyin", "kuaishou", "wechat"],
  "accounts": {
    "xhs": "cookiesFile/xhs_account.json",
    "douyin": "cookiesFile/douyin_account.json",
    "kuaishou": "cookiesFile/kuaishou_account.json",
    "wechat": "cookiesFile/wechat_account.json"
  }
}
```

## 故障排除

### Cookie 过期
```bash
python {platform}_uploader.py login
```

### 视频文件找不到
使用绝对路径或相对于项目根目录的路径。

### 上传失败
查看错误信息，修复后重新运行或单独重试失败的平台。

## 更多信息

- 详细文档: [.claude/skills/multi-platform-publish/README.md](.claude/skills/multi-platform-publish/README.md)
- Skill 定义: [.claude/skills/multi-platform-publish/SKILL.md](.claude/skills/multi-platform-publish/SKILL.md)
- 项目主页: [README.md](README.md)
