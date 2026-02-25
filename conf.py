# -*- coding: utf-8 -*-
"""
配置文件
"""
from pathlib import Path

# 项目根目录
BASE_DIR = Path(__file__).parent

# Chrome 浏览器路径（可选，留空则使用 Playwright 自带的 Chromium）
LOCAL_CHROME_PATH = None

# 示例：
# Windows: LOCAL_CHROME_PATH = "C:/Program Files/Google/Chrome/Application/chrome.exe"
# macOS: LOCAL_CHROME_PATH = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
# Linux: LOCAL_CHROME_PATH = "/usr/bin/google-chrome"
