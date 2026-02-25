#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
抖音统一上传脚本 - 支持登录和上传功能
使用方法：
  登录: python douyin_uploader.py login
  上传: python douyin_uploader.py upload --video 视频.mp4 --title 标题 --desc 描述 --tags 标签1,标签2
  或使用元数据文件: python douyin_uploader.py upload --video 视频.mp4 --metadata metadata.json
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

    print("=" * 80 + "\n🔐 抖音创作者中心登录\n" + "=" * 80)
    print(f"\n📁 Cookie文件: {account_path}\n")

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False, executable_path=LOCAL_CHROME_PATH or None)
        context = await browser.new_context(viewport={'width': 1600, 'height': 900})
        page = await context.new_page()

        try:
            print("📂 打开抖音创作者中心...")
            await page.goto("https://creator.douyin.com/")
            print("   ✅ 页面加载完成\n⚠️  请使用抖音扫码或手机号登录\n   登录成功后，在Playwright调试器中点击【继续】按钮\n")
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
            title, description = title or data.get('title', '')[:30], description or data.get('description', '')
            tags_str = data.get('tags', '')
            tags = tags or ([t.strip() for t in tags_str.split(',')] if isinstance(tags_str, str) else tags_str)

    if not title:
        return print("❌ 缺少标题参数")

    tags = (tags or [])[:5]

    print("=" * 80 + "\n🚀 抖音智能上传\n" + "=" * 80)
    print(f"\n📹 视频: {video_file.name} ({video_file.stat().st_size/1024/1024:.1f} MB)")
    print(f"📝 标题: {title}\n📄 描述: {description[:50] if description else '无'}...")
    print(f"🏷️  标签: {', '.join(tags)}\n🔑 账号: {account_path.name}\n")

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False, executable_path=LOCAL_CHROME_PATH or None)
        context = await browser.new_context(viewport={'width': 1600, 'height': 900}, storage_state=str(account_path))
        page = await context.new_page()

        try:
            print("📂 打开抖音创作者中心...")
            await page.goto("https://creator.douyin.com/creator-micro/content/upload")
            await page.wait_for_url("**/content/upload", timeout=15000)
            print("   ✅ 页面加载完成\n")
            await asyncio.sleep(5)

            print("📤 上传视频文件...")
            await page.locator("input[type='file']").first.set_input_files(str(video_file))
            print("   ✅ 已选择文件\n⏳ 等待跳转到发布页面...")

            while True:
                try:
                    await page.wait_for_url("**/content/publish*", timeout=3000)
                    break
                except:
                    try:
                        await page.wait_for_url("**/content/post/video*", timeout=3000)
                        break
                    except:
                        await asyncio.sleep(0.5)
            print("   ✅ 成功进入发布页面\n⏳ 检测视频上传状态...")

            elapsed = 0
            while elapsed < 300:
                if await page.locator('[class^="long-card"] div:has-text("重新上传")').count() > 0:
                    print("✅ 检测到重新上传按钮（上传完成）\n")
                    break
                await asyncio.sleep(3)
                elapsed += 3
                if elapsed % 15 == 0:
                    print(f"   已等待 {elapsed}s / 300s...")

            print("📝 填充标题...")
            title_input = page.locator("input[placeholder='填写作品标题，为作品获得更多流量']")
            if await title_input.count() > 0:
                await title_input.click()
                await asyncio.sleep(0.3)
                await title_input.fill(title)
                print(f"   ✅ 标题: {title}")

            if description:
                print("\n📝 填充描述...")
                desc_area = page.locator(".notranslate").first
                if await desc_area.count() > 0:
                    await desc_area.click()
                    await asyncio.sleep(0.5)
                    await page.keyboard.press("Control+KeyA")
                    await page.keyboard.press("Delete")
                    await asyncio.sleep(0.3)
                    await page.keyboard.type(description, delay=10)
                    print(f"   ✅ 描述: {description[:50]}...")

            if tags:
                print("\n🏷️  填充话题标签...")
                for tag in tags:
                    await page.type(".zone-container", "#" + tag)
                    await page.press(".zone-container", "Space")
                    await asyncio.sleep(0.3)
                print(f"   ✅ 标签: {len(tags)} 个")

            print("\n📸 处理封面...")
            await asyncio.sleep(1)
            covers = page.locator('[class*="recommendCover"]')
            if await covers.count() > 0:
                await covers.first.click()
                await asyncio.sleep(1)
                print("   ✅ 已选择第一个推荐封面")
                if await page.get_by_text("是否确认应用此封面？").count() > 0:
                    await page.get_by_role("button", name="确定").click()
                    await asyncio.sleep(1)
                    print("   ✅ 已确认应用封面")

            print("\n" + "=" * 80)
            print("⚠️  请在浏览器中检查以下内容：\n   1. 视频是否上传完成\n   2. 标题和描述是否正确")
            print("   3. 标签是否正确\n   4. 封面是否需要调整")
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
    parser = argparse.ArgumentParser(description='抖音视频上传工具')
    parser.add_argument('action', choices=['login', 'upload'], help='操作类型：login(登录) 或 upload(上传)')
    parser.add_argument('--account', default=str(BASE_DIR / "cookiesFile" / "douyin_account.json"), help='Cookie文件路径')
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
            return print("❌ 上传操作需要指定 --video 参数")
        tags = [t.strip() for t in args.tags.split(',')] if args.tags else None
        asyncio.run(upload(args.video, args.account, args.title, args.desc, tags, args.metadata))


if __name__ == "__main__":
    main()
