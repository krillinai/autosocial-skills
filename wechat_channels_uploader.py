#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
微信视频号统一上传脚本
支持登录和上传功能
"""

import asyncio
import sys
import io
import json
import argparse
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', line_buffering=True)

from playwright.async_api import async_playwright, Page
from conf import BASE_DIR, LOCAL_CHROME_PATH


async def login(account_file: str):
    """微信视频号登录"""
    account_path = Path(account_file)
    account_path.parent.mkdir(parents=True, exist_ok=True)

    print("=" * 80)
    print("🔐 微信视频号登录")
    print("=" * 80)
    print(f"\n📁 Cookie文件: {account_path}\n")

    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(
            headless=False,
            executable_path=LOCAL_CHROME_PATH if LOCAL_CHROME_PATH else None
        )
        context = await browser.new_context(viewport={'width': 1600, 'height': 900})
        page = await context.new_page()

        try:
            print("📂 打开微信视频号...")
            await page.goto("https://channels.weixin.qq.com")
            print("   ✅ 页面加载完成\n")
            print("⚠️  请使用微信扫码登录")
            print("   登录成功后，在Playwright调试器中点击【继续】按钮\n")

            await page.pause()

            await context.storage_state(path=str(account_path))
            print("\n✅ 登录成功！Cookie已保存")
            print(f"📄 Cookie文件: {account_path}\n")

        except Exception as e:
            print(f"\n❌ 登录失败: {e}")
        finally:
            await context.close()
            await browser.close()


def format_short_title(title: str) -> str:
    """格式化短标题（6-16字符）"""
    allowed_special_chars = "《》\"\":+?%°"
    filtered_chars = []
    for char in title:
        if char.isalnum() or char in allowed_special_chars:
            filtered_chars.append(char)
        elif char == ',':
            filtered_chars.append(' ')

    formatted = ''.join(filtered_chars)

    if len(formatted) > 16:
        formatted = formatted[:16]
    elif len(formatted) < 6:
        formatted += ' ' * (6 - len(formatted))

    return formatted


async def upload(video_path: str, account_file: str, title: str = None,
                description: str = None, tags: list = None, metadata_file: str = None):
    """微信视频号视频上传"""

    video_file = Path(video_path)
    account_path = Path(account_file)

    if not video_file.exists():
        print(f"❌ 视频文件不存在: {video_file}")
        return False

    if not account_path.exists():
        print(f"❌ Cookie文件不存在: {account_path}")
        print(f"💡 请先运行: python {sys.argv[0]} login")
        return False

    # 加载元数据
    if metadata_file:
        with open(metadata_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
            title = title or data.get('title', '')
            description = description or data.get('description', '')
            tags_str = data.get('tags', '')
            if isinstance(tags_str, str):
                tags = tags or [t.strip() for t in tags_str.split(',') if t.strip()]
            else:
                tags = tags or tags_str

    if not title:
        print("❌ 缺少标题参数")
        return False

    tags = (tags or [])[:3]  # 视频号建议3个标签

    print("=" * 80)
    print("🚀 微信视频号智能上传")
    print("=" * 80)
    print(f"\n📹 视频: {video_file.name} ({video_file.stat().st_size / 1024 / 1024:.1f} MB)")
    print(f"📝 描述: {description[:50] if description else title[:50]}...")
    print(f"📌 短标题: {title[:16]}")
    print(f"🏷️  标签: {', '.join(tags)}")
    print(f"🔑 账号: {account_path.name}\n")

    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(
            headless=False,
            executable_path=LOCAL_CHROME_PATH if LOCAL_CHROME_PATH else None
        )
        context = await browser.new_context(
            viewport={'width': 1600, 'height': 900},
            storage_state=str(account_path)
        )
        page = await context.new_page()

        try:
            # 打开上传页面
            print("📂 打开视频号发布页面...")
            url = "https://channels.weixin.qq.com/platform/post/create"
            await page.goto(url)
            await page.wait_for_url(url, timeout=15000)
            print("   ✅ 页面加载完成\n")

            await asyncio.sleep(5)

            # 上传视频
            print("📤 上传视频文件...")
            file_input = page.locator('input[type="file"]')
            if await file_input.count() > 0:
                await file_input.first.set_input_files(str(video_file))
                print("   ✅ 已选择文件\n")

            # 等待上传完成
            print("⏳ 检测视频上传状态...")
            elapsed = 0
            max_wait = 180

            while elapsed < max_wait:
                try:
                    publish_btn = page.get_by_role("button", name="发表")
                    if await publish_btn.count() > 0:
                        btn_class = await publish_btn.get_attribute('class')
                        if btn_class and 'weui-desktop-btn_disabled' not in btn_class:
                            print("✅ 检测到发表按钮已启用（上传完成）\n")
                            break
                except:
                    pass

                await asyncio.sleep(3)
                elapsed += 3

                if elapsed % 15 == 0:
                    print(f"   已等待 {elapsed}s / {max_wait}s...")

            # 填充描述和标签
            print("📝 填充描述和标签...")
            description_editor = page.locator("div.input-editor")
            if await description_editor.count() > 0:
                await description_editor.click()
                await asyncio.sleep(0.5)

                desc_content = description or title
                await page.keyboard.type(desc_content, delay=20)
                await page.keyboard.press("Enter")
                print(f"   ✅ 描述: {desc_content[:50]}...")

                for tag in tags:
                    await page.keyboard.type(f"#{tag}", delay=20)
                    await page.keyboard.press("Space")
                    await asyncio.sleep(0.5)

                print(f"   ✅ 标签: {len(tags)} 个")

            # 填充短标题
            print("\n📝 填充短标题...")
            short_title = format_short_title(title)
            short_title_input = page.get_by_text("短标题", exact=True).locator("..").locator(
                "xpath=following-sibling::div").locator('span input[type="text"]')

            if await short_title_input.count() > 0:
                await short_title_input.click()
                await short_title_input.fill(short_title)
                print(f"   ✅ 短标题: {short_title} ({len(short_title)}字符)")

            # 手动确认
            print("\n" + "=" * 80)
            print("⚠️  请在浏览器中检查以下内容：")
            print("   1. 视频是否上传完成")
            print("   2. 描述和标签是否正确")
            print("   3. 短标题是否正确（6-16字符）")
            print("   4. 封面是否需要调整")
            print("\n   ⚠️  请手动点击【发表】按钮完成发布")
            print("   发布完成后，在Playwright调试器中点击【继续】按钮")
            print("=" * 80 + "\n")

            await page.pause()

            print("\n✅ 流程完成！")
            await context.storage_state(path=str(account_path))
            print("💾 Cookie已更新")

            await asyncio.sleep(3)
            return True

        except Exception as e:
            print(f"\n❌ 上传过程出错: {e}")
            import traceback
            traceback.print_exc()
            return False
        finally:
            await context.close()
            await browser.close()


def main():
    parser = argparse.ArgumentParser(description='微信视频号上传工具')
    parser.add_argument('action', choices=['login', 'upload'], help='操作类型：login(登录) 或 upload(上传)')
    parser.add_argument('--account', default=str(BASE_DIR / "cookiesFile" / "wechat_channels_account.json"),
                       help='Cookie文件路径')
    parser.add_argument('--video', help='视频文件路径')
    parser.add_argument('--title', help='视频标题')
    parser.add_argument('--desc', help='视频描述')
    parser.add_argument('--tags', help='标签，逗号分隔')
    parser.add_argument('--metadata', help='元数据JSON文件路径')

    args = parser.parse_args()

    if args.action == 'login':
        asyncio.run(login(args.account))
    elif args.action == 'upload':
        if not args.video:
            print("❌ 上传操作需要指定 --video 参数")
            return

        tags = [t.strip() for t in args.tags.split(',')] if args.tags else None
        asyncio.run(upload(
            video_path=args.video,
            account_file=args.account,
            title=args.title,
            description=args.desc,
            tags=tags,
            metadata_file=args.metadata
        ))


if __name__ == "__main__":
    main()
