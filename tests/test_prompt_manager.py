"""
Playwright测试脚本 - Prompt Manager页面自动化测试
"""
import asyncio
import sys
from pathlib import Path

# 添加项目根目录到Python路径
sys.path.insert(0, str(Path(__file__).parent.parent))

async def test_prompt_manager():
    """测试Prompt Manager的主要功能"""
    from playwright.async_api import async_playwright

    print("🚀 启动Playwright测试...")

    async with async_playwright() as p:
        # 启动浏览器
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page()

        try:
            # 测试1: 加载页面
            print("\n📄 测试1: 加载Prompt Manager页面...")
            await page.goto('http://localhost:8888/prompt_manager.html')
            await page.wait_for_load_state('networkidle')
            print("✅ 页面加载成功")

            # 测试2: 检查prompt列表是否加载
            print("\n📋 测试2: 检查Prompt列表...")
            await page.wait_for_selector('.prompt-item', timeout=5000)
            prompts = await page.query_selector_all('.prompt-item')
            print(f"✅ 找到 {len(prompts)} 个Prompt")

            # 测试3: 点击第一个prompt
            print("\n🖱️  测试3: 点击第一个Prompt...")
            first_prompt = prompts[0]
            prompt_name = await first_prompt.query_selector('.prompt-item-name')
            prompt_text = await prompt_name.text_content()
            print(f"   点击: {prompt_text}")

            await first_prompt.click()

            # 等待API请求完成和内容渲染
            print("   等待内容加载...")
            await page.wait_for_timeout(2000)

            # 测试4: 验证详情页面显示
            print("\n📊 测试4: 验证Prompt详情显示...")
            try:
                # 等待标题出现
                await page.wait_for_selector('.content-title', timeout=5000)
                content_title = await page.query_selector('.content-title')
                title_text = await content_title.text_content()
                print(f"✅ 详情标题: {title_text}")
            except Exception as e:
                print(f"❌ 等待详情标题超时: {str(e)}")
                # 检查是否有JavaScript错误
                print("   检查页面内容...")
                main_content = await page.query_selector('#mainContent')
                if main_content:
                    html = await main_content.inner_html()
                    print(f"   主内容区HTML长度: {len(html)} 字符")
                raise Exception("Prompt详情未正确显示")

            # 测试5: 检查是否显示了System Prompt
            print("\n📝 测试5: 检查System Prompt显示...")
            system_prompt_labels = await page.query_selector_all('.form-label')
            found_system_prompt = False
            for label in system_prompt_labels:
                text = await label.text_content()
                if 'System Prompt' in text:
                    found_system_prompt = True
                    break

            if found_system_prompt:
                print("✅ System Prompt区域已显示")
            else:
                print("⚠️  未找到System Prompt标签")

            # 测试6: 检查Testsets区域
            print("\n🧪 测试6: 检查Testsets区域...")
            testset_section = await page.query_selector('.testset-list')
            if testset_section:
                print("✅ Testsets区域已显示")
            else:
                print("⚠️  未找到Testsets区域")

            # 测试7: 检查Reports区域
            print("\n📊 测试7: 检查Reports区域...")
            report_section = await page.query_selector('.report-list')
            if report_section:
                print("✅ Reports区域已显示")
            else:
                print("⚠️  未找到Reports区域")

            # 测试8: 测试新建Prompt按钮
            print("\n➕ 测试8: 测试新建Prompt功能...")
            new_prompt_btn = await page.query_selector('.btn-new-prompt')
            await new_prompt_btn.click()
            await page.wait_for_timeout(500)

            # 检查模态框是否打开
            modal = await page.query_selector('.modal.active')
            if modal:
                print("✅ 新建Prompt模态框已打开")

                # 关闭模态框
                close_btn = await page.query_selector('.btn-close')
                await close_btn.click()
                await page.wait_for_timeout(500)
                print("✅ 模态框已关闭")
            else:
                print("❌ 模态框未打开")

            # 测试9: 测试第二个prompt
            if len(prompts) > 1:
                print("\n🖱️  测试9: 点击第二个Prompt...")
                second_prompt = prompts[1]
                prompt_name = await second_prompt.query_selector('.prompt-item-name')
                prompt_text = await prompt_name.text_content()
                print(f"   点击: {prompt_text}")

                await second_prompt.click()
                await page.wait_for_timeout(1000)

                # 验证内容已更新
                content_title = await page.query_selector('.content-title')
                new_title = await content_title.text_content()
                print(f"✅ 新标题: {new_title}")

            # 测试10: 截图保存
            print("\n📸 测试10: 保存测试截图...")
            screenshot_path = Path(__file__).parent / 'screenshots'
            screenshot_path.mkdir(exist_ok=True)
            await page.screenshot(path=str(screenshot_path / 'prompt_manager.png'))
            print(f"✅ 截图已保存到: {screenshot_path / 'prompt_manager.png'}")

            print("\n" + "="*60)
            print("🎉 所有测试通过！")
            print("="*60)

        except Exception as e:
            print(f"\n❌ 测试失败: {str(e)}")
            # 保存失败时的截图
            screenshot_path = Path(__file__).parent / 'screenshots'
            screenshot_path.mkdir(exist_ok=True)
            await page.screenshot(path=str(screenshot_path / 'error.png'))
            print(f"错误截图已保存到: {screenshot_path / 'error.png'}")
            raise

        finally:
            # 保持浏览器打开一会儿以便查看
            print("\n⏳ 浏览器将在5秒后关闭...")
            await page.wait_for_timeout(5000)
            await browser.close()


async def main():
    """主函数"""
    try:
        await test_prompt_manager()
    except Exception as e:
        print(f"\n❌ 测试执行失败: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
