#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
快手统一上传脚本 - 支持登录和上传功能
使用方法：
  登录: python kuaishou_uploader.py login
  上传: python kuaishou_uploader.py upload --video 视频.mp4 --title 标题 --desc 描述 --tags 标签1,标签2
  或使用元数据文件: python kuaishou_uploader.py upload --video 视频.mp4 --metadata metadata.json
"""

import asyncio, sys, io, json, argparse
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', line_buffering=True)

from playwright.async_api import async_playwright
from conf import BASE_DIR, LOCAL_CHROME_PATH


async def login(account_file: str):
    account_path = Path(account_file)
    account_path.parent.mkdir(parents=True, exist_ok=True)

    print("=" * 80 + "\n🔐 快手创作者中心登录\n" + "=" * 80)
    print(f"\n📁 Cookie文件: {account_path}\n")

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False, executable_path=LOCAL_CHROME_PATH or None)
        context = await browser.new_context(viewport={'width': 1600, 'height': 900})
        page = await context.new_page()

        try:
            print("📂 打开快手创作者中心...")
            await page.goto("https://cp.kuaishou.com")
            print("   ✅ 页面加载完成\n⚠️  请使用快手扫码或手机号登录\n   登录成功后，在Playwright调试器中点击【继续】按钮\n")
            await page.pause()
            await context.storage_state(path=str(account_path))
            print(f"\n✅ 登录成功！Cookie已保存\n📄 Cookie文件: {account_path}\n")
        except Exception as e:
            print(f"\n❌ 登录失败: {e}")
        finally:
            await context.close()
            await browser.close()


async def upload(video_path, account_file, title=None, description=None, tags=None, metadata_file=None):
    video_file, account_path = Path(video_path), Path(account_file)

    if not video_file.exists():
        return print(f"❌ 视频文件不存在: {video_file}")
    if not account_path.exists():
        return print(f"❌ Cookie文件不存在: {account_path}\n💡 请先运行: python {sys.argv[0]} login")

    if metadata_file:
        with open(metadata_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
            title, description = title or data.get('title', ''), description or data.get('description', '')
            tags_str = data.get('tags', '')
            tags = tags or ([t.strip() for t in tags_str.split(',')] if isinstance(tags_str, str) else tags_str)

    if not title:
        return print("❌ 缺少标题参数")

    tags = (tags or [])[:3]  # 快手只能添加3个标签

    print("=" * 80 + "\n🚀 快手智能上传\n" + "=" * 80)
    print(f"\n📹 视频: {video_file.name} ({video_file.stat().st_size/1024/1024:.1f} MB)")
    print(f"📝 标题: {title}\n📄 描述: {description[:50] if description else '无'}...")
    print(f"🏷️  标签: {', '.join(tags)}\n🔑 账号: {account_path.name}\n")

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False, executable_path=LOCAL_CHROME_PATH or None)
        context = await browser.new_context(viewport={'width': 1600, 'height': 900}, storage_state=str(account_path))
        page = await context.new_page()

        try:
            print("📂 打开快手创作者中心...")
            await page.goto("https://cp.kuaishou.com/article/publish/video")
            await page.wait_for_url("**/publish/video", timeout=15000)
            print("   ✅ 页面加载完成\n")

            print("📤 上传视频文件...")
            upload_button = page.locator("button[class^='_upload-btn']")
            await upload_button.wait_for(state='visible')

            async with page.expect_file_chooser() as fc_info:
                await upload_button.click()
            file_chooser = await fc_info.value
            await file_chooser.set_files(str(video_file))
            print("   ✅ 已选择文件\n")

            await asyncio.sleep(2)

            # 处理"我知道了"弹窗
            new_feature_button = page.locator('button[type="button"] span:text("我知道了")')
            if await new_feature_button.count() > 0:
                await new_feature_button.click()
                print("   ✅ 已关闭新功能提示\n")

            print("📝 填充标题、描述和标签...")
            desc_area = page.get_by_text("描述").locator("xpath=following-sibling::div")
            await desc_area.click()
            await asyncio.sleep(0.5)

            await page.keyboard.press("Backspace")
            await page.keyboard.press("Control+KeyA")
            await page.keyboard.press("Delete")
            await asyncio.sleep(0.3)

            await page.keyboard.type(title)
            await page.keyboard.press("Enter")
            print(f"   ✅ 标题: {title}")

            if description:
                await page.keyboard.press("Enter")
                await page.keyboard.type(description, delay=10)
                await page.keyboard.press("Enter")
                print(f"   ✅ 描述: {description[:50]}...")

            for i, tag in enumerate(tags, start=1):
                await page.keyboard.type(f"#{tag} ")
                await asyncio.sleep(1)
                print(f"   ✅ 添加第 {i} 个标签: {tag}")

            print(f"   ✅ 共添加 {len(tags)} 个标签")

            print("\n⏳ 检测视频上传状态...")
            elapsed = 0
            while elapsed < 120:
                if await page.locator("text=上传中").count() == 0:
                    print("✅ 视频上传完成\n")
                    break
                await asyncio.sleep(2)
                elapsed += 2
                if elapsed % 10 == 0:
                    print(f"   已等待 {elapsed}s / 120s...")

            print("=" * 80)
            print("⚠️  请在浏览器中检查以下内容：\n   1. 视频是否上传完成\n   2. 标题、描述和标签是否正确")
            print("   3. 封面是否需要调整\n   4. 是否需要添加其他设置")
            print("\n   ⚠️  请手动点击【发布】按钮完成发布\n   发布完成后，在Playwright调试器中点击【继续】按钮")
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
    parser = argparse.ArgumentParser(description='快手视频上传工具')
    parser.add_argument('action', choices=['login', 'upload'], help='操作类型：login(登录) 或 upload(上传)')
    parser.add_argument('--account', default=str(BASE_DIR / "cookiesFile" / "kuaishou_account.json"), help='Cookie文件路径')
    parser.add_argument('--video', help='视频文件路径')
    parser.add_argument('--title', help='视频标题')
    parser.add_argument('--desc', help='视频描述')
    parser.add_argument('--tags', help='标签，逗号分隔（最多3个）')
    parser.add_argument('--metadata', help='元数据JSON文件路径')

    args = parser.parse_args()

    if args.action == 'login':
        asyncio.run(login(args.account))
    elif args.action == 'upload':
        if not args.video:
            return print("❌ 上传操作需要指定 --video 参数")
        tags = [t.strip() for t in args.tags.split(',')] if args.tags else None
        asyncio.run(upload(args.video, args.account, args.title, args.desc, tags, args.metadata))


if __name__ == "__main__":
    main()
