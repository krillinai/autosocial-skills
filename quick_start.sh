#!/bin/bash

echo "================================"
echo "Auto Social 快速开始向导"
echo "================================"
echo ""

# 检查 Python
if ! command -v python &> /dev/null; then
    echo "❌ 未找到 Python，请先安装 Python 3.8+"
    exit 1
fi

echo "✅ Python 已安装"

# 安装依赖
echo ""
echo "📦 安装依赖..."
pip install playwright
playwright install chromium

echo ""
echo "✅ 依赖安装完成"
echo ""
echo "================================"
echo "下一步操作："
echo "================================"
echo ""
echo "1. 登录平台（选择一个）："
echo "   python xhs_uploader.py login              # 小红书"
echo "   python douyin_uploader.py login           # 抖音"
echo "   python kuaishou_uploader.py login         # 快手"
echo "   python wechat_channels_uploader.py login  # 微信视频号"
echo ""
echo "2. 上传视频："
echo "   python xhs_uploader.py upload --video 视频.mp4 --metadata metadata_example.json"
echo ""
echo "详细文档请查看 README.md"
echo ""
