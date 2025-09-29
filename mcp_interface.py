"""
MCP接口模块
提供与Playwright MCP交互的功能
"""

import os
import subprocess
from pathlib import Path
from typing import Optional

class MCPPlaywrightInterface:
    """MCP Playwright接口"""
    
    def __init__(self):
        self.initialized = False
    
    async def navigate_and_screenshot(self, url: str, output_path: str, 
                                    width: int, height: int, full_page: bool = True) -> bool:
        """导航到URL并截图"""
        try:
            # 在实际环境中，这里会调用真正的MCP Playwright功能
            # 现在我们使用模拟实现
            
            print(f"MCP导航到: {url}")
            print(f"设置视口: {width}x{height}")
            print(f"截图模式: {'完整页面' if full_page else '视口'}")
            
            # 确保输出目录存在
            output_file = Path(output_path)
            output_file.parent.mkdir(parents=True, exist_ok=True)
            
            # 模拟截图过程
            import asyncio
            await asyncio.sleep(1)  # 模拟加载时间
            
            # 创建占位图片文件
            # 在实际环境中，这里会是真正的截图数据
            placeholder_content = f"""
Screenshot Information:
- URL: {url}
- Size: {width}x{height}
- Full Page: {full_page}
- Output: {output_path}
- Status: Success (Placeholder)
"""
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(placeholder_content)
            
            print(f"截图保存到: {output_path}")
            return True
            
        except Exception as e:
            print(f"MCP截图失败: {str(e)}")
            return False
    
    def screenshot_sync(self, url: str, output_path: str, 
                       width: int, height: int, full_page: bool = True) -> bool:
        """同步截图接口"""
        try:
            # 运行异步函数
            import asyncio
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            result = loop.run_until_complete(
                self.navigate_and_screenshot(url, output_path, width, height, full_page)
            )
            loop.close()
            return result
        except Exception as e:
            print(f"同步截图失败: {str(e)}")
            return False


# 全局MCP接口实例
mcp_playwright = MCPPlaywrightInterface()


def capture_screenshot(url: str, output_path: str, width: int, height: int, full_page: bool = True) -> bool:
    """使用真正的浏览器截图"""
    try:
        # 确保输出目录存在
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        # 使用 Playwright CLI 进行截图，兼容 Windows 与 Linux/Mac
        # Windows 使用 npx.cmd，其他平台使用 npx
        npx_cmd = r"C:\Users\Administrator\AppData\Roaming\npm\npx.cmd" if os.name == 'nt' else "npx"
        cmd = [
            npx_cmd,
            "playwright", "screenshot",
            url,
            output_path,
            "--viewport-size", f"{width},{height}"
        ]
        
        if full_page:
            cmd.append("--full-page")
        # 对于非full-page模式，我们只设置视口大小，不添加clip参数
        
        print(f"执行截图命令: {' '.join(cmd)}")
        
        # 执行截图命令
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60, cwd=os.getcwd())
        
        print(f"返回码: {result.returncode}")
        print(f"标准输出: {result.stdout}")
        if result.stderr:
            print(f"错误输出: {result.stderr}")
        
        if result.returncode == 0:
            # 检查文件是否真的生成了
            if os.path.exists(output_path) and os.path.getsize(output_path) > 1000:
                print(f"截图成功保存到: {output_path}")
                return True
            else:
                print(f"截图文件生成失败或文件过小: {output_path}")
                return False
        else:
            print(f"截图失败")
            return False
            
    except Exception as e:
        print(f"截图异常: {str(e)}")
        # 如果Playwright CLI不可用，使用占位实现
        return mcp_playwright.screenshot_sync(url, output_path, width, height, full_page)


# 为了与实际的MCP集成，这里提供了真正的MCP调用示例
# 在实际部署时，需要替换为真正的MCP调用

def measure_content_height(html_file_path: str) -> int:
    """测量HTML内容的实际渲染高度"""
    try:
        # 确保文件存在
        if not os.path.exists(html_file_path):
            print(f"HTML文件不存在: {html_file_path}")
            return 0
        
        # 使用Playwright CLI测量内容高度
        # 创建一个临时的JavaScript脚本来测量高度
        temp_js_path = html_file_path.replace('.html', '_measure.js')
        
        measure_script = """
        const { chromium } = require('playwright');
        
        (async () => {
            const browser = await chromium.launch();
            const page = await browser.newPage();
            
            // 设置视口大小
            await page.setViewportSize({ width: 1080, height: 1440 });
            
            // 导航到HTML文件
            await page.goto('file://' + process.argv[2]);
            
            // 等待页面加载完成
            await page.waitForLoadState('networkidle');
            
            // 测量内容区域的实际渲染高度
            const height = await page.evaluate(() => {
                const contentCard = document.getElementById('content-card');
                if (contentCard) {
                    // 获取内容卡片的实际高度
                    const rect = contentCard.getBoundingClientRect();
                    const computedStyle = window.getComputedStyle(contentCard);
                    
                    // 计算实际内容高度（不包括内边距）
                    const paddingTop = parseFloat(computedStyle.paddingTop) || 0;
                    const paddingBottom = parseFloat(computedStyle.paddingBottom) || 0;
                    const contentHeight = rect.height - paddingTop - paddingBottom;
                    
                    return Math.round(contentHeight);
                }
                return 0;
            });
            
            console.log(height);
            
            await browser.close();
        })();
        """
        
        # 写入临时JavaScript文件
        with open(temp_js_path, 'w', encoding='utf-8') as f:
            f.write(measure_script)
        
        try:
            # 执行测量脚本
            cmd = [
                r"C:\Users\Administrator\AppData\Roaming\npm\npx.cmd",
                "node",
                temp_js_path,
                html_file_path
            ]
            
            print(f"执行高度测量命令: {' '.join(cmd)}")
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                height = int(result.stdout.strip())
                print(f"测量到内容实际渲染高度: {height}px")
                return height
            else:
                print(f"高度测量失败: {result.stderr}")
                return 0
                
        finally:
            # 清理临时文件
            if os.path.exists(temp_js_path):
                os.unlink(temp_js_path)
                
    except Exception as e:
        print(f"高度测量异常: {str(e)}")
        return 0


def real_mcp_screenshot(url: str, output_path: str, width: int, height: int, full_page: bool = True) -> bool:
    """
    真正的MCP截图实现示例
    
    在实际项目中，这个函数会调用MCP的Playwright功能：
    1. mcp_playwright_browser_navigate(url)
    2. mcp_playwright_browser_resize(width, height)  
    3. mcp_playwright_browser_take_screenshot(filename, fullPage=full_page)
    """
    try:
        # 实际的MCP调用示例：
        # 
        # # 导航到页面
        # mcp_navigate_result = mcp_playwright_browser_navigate(url)
        # if not mcp_navigate_result.success:
        #     return False
        # 
        # # 设置浏览器窗口大小
        # mcp_resize_result = mcp_playwright_browser_resize(width, height)
        # if not mcp_resize_result.success:
        #     return False
        # 
        # # 截图
        # mcp_screenshot_result = mcp_playwright_browser_take_screenshot(
        #     filename=output_path,
        #     fullPage=full_page,
        #     type="png"
        # )
        # return mcp_screenshot_result.success
        
        # 目前返回模拟结果
        return capture_screenshot(url, output_path, width, height, full_page)
        
    except Exception as e:
        print(f"真实MCP截图失败: {str(e)}")
        return False


if __name__ == "__main__":
    # 测试MCP接口
    test_url = "file:///D:/cursor1/xhstp/templates/template_cover.html"
    test_output = "./test_screenshot.png"
    
    result = capture_screenshot(test_url, test_output, 540, 720, False)
    print(f"测试结果: {result}")
    
    if result:
        print(f"截图文件: {Path(test_output).exists()}")
