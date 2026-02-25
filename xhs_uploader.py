#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
小红书统一上传脚本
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
    """小红书登录"""
    account_path = Path(account_file)
    account_path.parent.mkdir(parents=True, exist_ok=True)

    print("=" * 80)
    print("🔐 小红书创作者中心登录")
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
            print("📂 打开小红书创作者中心...")
            await page.goto("https://creator.xiaohongshu.com")
            print("   ✅ 页面加载完成\n")
            print("⚠️  请使用小红书扫码或手机号登录")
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


async def upload(video_path: str, account_file: str, title: str = None,
                description: str = None, tags: list = None, metadata_file: str = None):
    """小红书视频上传"""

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

    print("=" * 80)
    print("🚀 小红书智能上传")
    print("=" * 80)
    print(f"\n📹 视频: {video_file.name} ({video_file.stat().st_size / 1024 / 1024:.1f} MB)")
    print(f"📝 标题: {title}")
    print(f"📄 描述: {description[:50] if description else '无'}...")
    print(f"🏷️  标签: {', '.join(tags) if tags else '无'}")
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
            print("📂 打开小红书创作者中心...")
            url = "https://creator.xiaohongshu.com/publish/publish?from=homepage&target=video"
            await page.goto(url)
            await page.wait_for_url(url, timeout=15000)
            print("   ✅ 页面加载完成\n")

            # 等待上传按钮出现（文件输入框通常是 hidden 状态，用 attached）
            await page.wait_for_selector('input.upload-input', state='attached', timeout=15000)
            await asyncio.sleep(1)  # 短暂等待确保页面稳定

            # 上传视频
            print("📤 上传视频文件...")
            selectors = [
                'input.upload-input',
                "div[class^='upload-content'] input[class='upload-input']",
            ]

            upload_input = None
            for selector in selectors:
                count = await page.locator(selector).count()
                if count > 0:
                    upload_input = page.locator(selector).first
                    print(f"   找到上传元素: {selector}")
                    break

            if upload_input:
                await upload_input.set_input_files(str(video_file), no_wait_after=True)
                print("   ✅ 已选择文件\n")
            else:
                print("   ⚠️ 未找到上传元素\n")
                await page.pause()

            # 等待上传完成
            print("⏳ 检测视频上传状态...")
            elapsed = 0
            max_wait = 180

            while elapsed < max_wait:
                try:
                    # 更精确的检测：视频预览 + 标题输入框可见
                    preview_count = await page.locator('div[class^="videoPlayer"], video').count()
                    title_input_count = await page.locator('input[placeholder*="标题"], input[placeholder*="title"]').count()
                    upload_progress_count = await page.locator('div[class*="upload"] [class*="progress"]').count()

                    if preview_count > 0 and title_input_count > 0 and upload_progress_count == 0:
                        print("✅ 检测到视频预览且页面就绪\n")
                        await asyncio.sleep(2)  # 等待 DOM 稳定
                        break
                except Exception as e:
                    print(f"   检测异常: {e}")

                await asyncio.sleep(3)
                elapsed += 3

                if elapsed % 15 == 0:
                    print(f"   已等待 {elapsed}s / {max_wait}s...")

            # 填充内容
            print("📝 填充内容...")

            # 填充标题（多重选择器 + 验证）
            title_filled = False
            title_selectors = [
                'input[placeholder*="标题"]',
                'input[placeholder*="title"]',
                'div[class*="title"] input[type="text"]',
                'div[class^="titleInput"] input[type="text"]',
            ]

            for selector in title_selectors:
                try:
                    title_input = page.locator(selector).first
                    if await title_input.count() > 0:
                        await title_input.wait_for(state='visible', timeout=5000)
                        await title_input.click()
                        await asyncio.sleep(0.3)
                        await title_input.fill('')
                        await title_input.fill(title)

                        # 触发事件
                        await title_input.dispatch_event('input')
                        await title_input.dispatch_event('change')

                        # 验证
                        await asyncio.sleep(0.5)
                        actual_value = await title_input.input_value()
                        if actual_value == title:
                            print(f"   ✅ 标题: {title}")
                            title_filled = True
                            break
                except Exception as e:
                    continue

            if not title_filled:
                print(f"   ⚠️ 标题填充失败，请手动填写")

            # 填充描述和标签（使用 JavaScript 直接设置）
            if description or tags:
                content = description if description else ""
                if tags:
                    content += ' ' + ' '.join([f'#{tag}' for tag in tags])

                desc_filled = False
                desc_selectors = [
                    'div[contenteditable="true"]',
                    'div[class*="editor"] div[contenteditable]',
                    'div[class^="content"] div[class^="c-input_inner"]',
                    'textarea[placeholder*="描述"]',
                ]

                for selector in desc_selectors:
                    try:
                        editor = page.locator(selector).first
                        if await editor.count() > 0:
                            await editor.wait_for(state='visible', timeout=5000)
                            await editor.click()
                            await asyncio.sleep(0.5)

                            # 使用 JavaScript 设置内容
                            import json
                            await editor.evaluate(f'''
                                (element) => {{
                                    element.innerText = {json.dumps(content)};
                                    element.dispatchEvent(new Event('input', {{ bubbles: true }}));
                                    element.dispatchEvent(new Event('change', {{ bubbles: true }}));
                                }}
                            ''')

                            # 验证
                            await asyncio.sleep(0.5)
                            actual_text = await editor.inner_text()
                            if description and description[:20] in actual_text:
                                print(f"   ✅ 描述: {description[:50]}...")
                                if tags:
                                    print(f"   ✅ 标签: {len(tags)} 个")
                                desc_filled = True
                                break
                    except Exception as e:
                        continue

                if not desc_filled:
                    print(f"   ⚠️ 描述填充失败，请手动填写")

            # 手动确认
            print("\n" + "=" * 80)
            print("⚠️  请在浏览器中检查以下内容：")
            print("   1. 视频是否上传完成")
            print("   2. 标题、描述和标签是否正确")
            print("   3. 封面是否需要调整")
            print("\n   ⚠️  请手动点击【发布】按钮完成发布")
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
    parser = argparse.ArgumentParser(description='小红书视频上传工具')
    parser.add_argument('action', choices=['login', 'upload'], help='操作类型：login(登录) 或 upload(上传)')
    parser.add_argument('--account', default=str(BASE_DIR / "cookiesFile" / "xhs_account.json"),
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
