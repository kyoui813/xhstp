"""
图片生成模块
使用Playwright MCP进行HTML截图，生成小红书风格图片
"""

import os
import json
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional
from jinja2 import Template
try:
    from mcp_interface import capture_screenshot
except ImportError:
    # 如果导入失败，使用占位实现
    def capture_screenshot(url, output_path, width, height, full_page=True):
        print(f"使用占位截图: {url} -> {output_path}")
        return True


class ImageGenerator:
    """图片生成器"""
    
    def __init__(self, output_folder: str, templates_folder: str):
        self.output_folder = Path(output_folder)
        self.templates_folder = Path(templates_folder)
        self.output_folder.mkdir(exist_ok=True)
    
    def generate_cover_html(self, main_title: str, subtitle: str, summary: str, banner_path: Optional[str] = None, avatar_path: Optional[str] = None) -> str:
        """生成首页HTML内容"""
        # 读取首页模板
        cover_template_path = self.templates_folder / 'template_cover.html'
        
        if not cover_template_path.exists():
            raise FileNotFoundError(f"首页模板文件不存在: {cover_template_path}")
        
        with open(cover_template_path, 'r', encoding='utf-8') as f:
            template_content = f.read()
        
        # 处理banner样式
        if banner_path and os.path.exists(banner_path):
            # 使用用户上传的banner图片作为背景
            banner_style = f'style="background-image: url(\'{banner_path}\'); background-size: cover; background-position: center;"'
        else:
            # 使用默认渐变背景
            banner_style = 'style="background: linear-gradient(135deg, #74b9ff, #fd79a8);"'
        
        # 处理头像样式
        if avatar_path and os.path.exists(avatar_path):
            # 使用用户上传的头像
            # 转换为正确的file://协议路径
            abs_avatar_path = os.path.abspath(avatar_path).replace('\\', '/')
            avatar_style = f'style="background-image: url(\'file:///{abs_avatar_path}\'); background-size: cover; background-position: center;"'
            print(f"使用用户头像: {abs_avatar_path}")
        else:
            # 使用默认头像
            default_avatar_path = os.path.join(os.path.dirname(__file__), 'tests', 'reference', 'top.jpg')
            if os.path.exists(default_avatar_path):
                # 转换为绝对路径
                abs_avatar_path = os.path.abspath(default_avatar_path).replace('\\', '/')
                avatar_style = f'style="background-image: url(\'file:///{abs_avatar_path}\'); background-size: cover; background-position: center;"'
                print(f"使用默认头像: {abs_avatar_path}")
            else:
                # 如果默认头像也不存在，使用占位符样式
                avatar_style = 'style="background: #f0f0f0; border: 3px solid #ddd;"'
                print("使用占位符头像")
        
        # 使用Jinja2模板引擎渲染
        template = Template(template_content)
        html_content = template.render(
            main_title=main_title,
            subtitle=subtitle or '💬 Add comment',
            intro_text=summary,
            banner_style=banner_style,
            avatar_style=avatar_style
        )
        
        return html_content
    
    def generate_content_html(self, page_content: str) -> str:
        """生成内容页HTML内容"""
        # 读取内容页模板
        content_template_path = self.templates_folder / 'template_content.html'
        
        if not content_template_path.exists():
            raise FileNotFoundError(f"内容页模板文件不存在: {content_template_path}")
        
        with open(content_template_path, 'r', encoding='utf-8') as f:
            template_content = f.read()
        
        # 在渲染前进行一次内容清洗，移除可能残留的 Markdown 围栏或孤立语言标记
        try:
            import re
            if page_content:
                t = page_content.replace('\r\n', '\n').replace('\r', '\n')
                # 去掉BOM
                t = t.lstrip('\ufeff')
                # 移除开头的```、``` html等围栏行
                t = re.sub(r"^\s*```\s*[\w-]*\s*$", "", t, flags=re.M)
                # 移除文本开头（或紧随空白）单独一行的 html 或 HTML
                t = re.sub(r"^\s*(?:<p[^>]*>\s*)?(?:`{0,3}\s*)?(html|HTML)\s*(?:</p>)?\s*(\r?\n)+", "", t)
                page_content = t
        except Exception:
            pass

        # 使用Jinja2模板引擎渲染
        template = Template(template_content)
        html_content = template.render(content_text=page_content)
        
        return html_content
    
    def save_temp_html(self, html_content: str, filename: str) -> str:
        """保存临时HTML文件"""
        temp_html_path = self.output_folder / f"temp_{filename}.html"
        
        with open(temp_html_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        return str(temp_html_path.absolute())
    
    def capture_screenshot_with_playwright(self, html_file_path: str, output_image_path: str, 
                                         viewport_width: int, viewport_height: int, 
                                         full_page: bool = True) -> bool:
        """使用Playwright MCP截图"""
        try:
            # 构造文件URL
            file_url = f"file:///{html_file_path.replace(os.sep, '/')}"
            
            print(f"开始截图: {file_url}")
            print(f"视口尺寸: {viewport_width}x{viewport_height}")
            print(f"完整页面: {full_page}")
            print(f"输出路径: {output_image_path}")
            
            # 使用实际的MCP截图实现
            return self.mcp_screenshot(file_url, output_image_path, viewport_width, viewport_height, full_page)
            
        except Exception as e:
            print(f"截图失败: {str(e)}")
            return False
    
    def mcp_screenshot(self, url: str, output_path: str, width: int, height: int, full_page: bool) -> bool:
        """实际的MCP截图实现"""
        try:
            # 调用MCP接口进行截图
            return capture_screenshot(url, output_path, width, height, full_page)
            
        except Exception as e:
            print(f"MCP截图失败: {str(e)}")
            return False
    
    def generate_images(self, content_data: Dict, banner_path: Optional[str] = None, avatar_path: Optional[str] = None, progress_callback=None) -> List[Dict]:
        """生成所有图片"""
        generated_images = []
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        main_title = content_data['main_title']
        
        # 清理标题中的特殊字符，用于文件名
        safe_title = "".join(c for c in main_title if c.isalnum() or c in (' ', '-', '_')).rstrip()
        safe_title = safe_title.replace(' ', '_')[:20]  # 限制长度
        
        try:
            total_pages = len(content_data['pages']) + 1  # +1 for cover page
            current_page = 0
            
            # 1. 生成首页
            if progress_callback:
                progress_callback('生成首页', 0, total_pages)
                
            cover_html = self.generate_cover_html(
                content_data['main_title'],
                content_data.get('subtitle', ''),
                content_data['summary'],
                banner_path,
                avatar_path
            )
            
            # 保存首页HTML
            cover_html_path = self.save_temp_html(cover_html, f"cover_{timestamp}")
            
            # 生成首页图片
            cover_image_filename = f"{safe_title}_{timestamp}_page_cover.png"
            cover_image_path = self.output_folder / cover_image_filename
            
            cover_success = self.capture_screenshot_with_playwright(
                cover_html_path,
                str(cover_image_path),
                540, 720,  # 首页视口尺寸
                False  # 首页不需要fullPage
            )
            
            if cover_success:
                generated_images.append({
                    'type': 'cover',
                    'filename': cover_image_filename,
                    'url': f'/output/{cover_image_filename}',
                    'page_number': 0
                })
                current_page += 1
                if progress_callback:
                    progress_callback('首页生成完成', current_page, total_pages)
            
            # 2. 生成内容页（按分页生成）
            for i, page_content in enumerate(content_data['pages'], 1):
                if progress_callback:
                    progress_callback(f'生成内容页第{i}页', current_page, total_pages)
                    
                content_html = self.generate_content_html(page_content)
                
                # 保存内容页HTML
                content_html_path = self.save_temp_html(content_html, f"content_{timestamp}_{i}")
                
                # 生成内容页图片
                content_image_filename = f"{safe_title}_{timestamp}_page_{i}.png"
                content_image_path = self.output_folder / content_image_filename
                
                content_success = self.capture_screenshot_with_playwright(
                    content_html_path,
                    str(content_image_path),
                    1080, 1440,  # 内容页视口尺寸
                    False  # 强制固定3:4视口，避免高度漂移
                )
                
                if content_success:
                    generated_images.append({
                        'type': 'content',
                        'filename': content_image_filename,
                        'url': f'/output/{content_image_filename}',
                        'page_number': i
                    })
                    current_page += 1
                    if progress_callback:
                        progress_callback(f'内容页第{i}页生成完成', current_page, total_pages)
            
            # 清理临时HTML文件
            self.cleanup_temp_files(timestamp)
            
            # 自动清理2天前的图片文件
            self.auto_cleanup_old_images(2)
            
            return generated_images
            
        except Exception as e:
            print(f"图片生成过程出错: {str(e)}")
            # 清理临时文件
            self.cleanup_temp_files(timestamp)
            raise e
    
    def cleanup_temp_files(self, timestamp: str):
        """清理临时HTML文件"""
        try:
            for temp_file in self.output_folder.glob(f"temp_*{timestamp}*.html"):
                temp_file.unlink()
        except Exception as e:
            print(f"清理临时文件失败: {str(e)}")
    
    def auto_cleanup_old_images(self, days_old: int = 2):
        """自动清理指定天数前的图片文件"""
        try:
            from datetime import datetime, timedelta
            
            # 计算截止时间
            cutoff_time = datetime.now() - timedelta(days=days_old)
            deleted_count = 0
            
            # 遍历output文件夹中的所有PNG文件
            for image_file in self.output_folder.glob("*.png"):
                try:
                    # 获取文件修改时间
                    file_mtime = datetime.fromtimestamp(image_file.stat().st_mtime)
                    
                    # 如果文件比截止时间更早，则删除
                    if file_mtime < cutoff_time:
                        image_file.unlink()
                        deleted_count += 1
                        print(f"已删除过期图片: {image_file.name}")
                        
                except Exception as e:
                    print(f"删除文件 {image_file.name} 失败: {str(e)}")
                    continue
            
            if deleted_count > 0:
                print(f"自动清理完成，共删除 {deleted_count} 个过期图片文件")
            else:
                print("没有找到需要清理的过期图片文件")
                
        except Exception as e:
            print(f"自动清理过程出错: {str(e)}")


# 实际的Playwright MCP截图函数
def capture_with_mcp(html_path: str, output_path: str, width: int, height: int, full_page: bool = True):
    """
    使用Playwright MCP进行截图的实际实现
    这个函数会在集成到app.py时被调用
    """
    try:
        # 在实际项目中，这里会调用MCP的Playwright功能
        # 例如：
        # 1. 导航到HTML文件
        # 2. 设置视口大小
        # 3. 截图并保存
        
        # 这是示例代码结构，实际实现需要根据MCP接口调整
        print(f"MCP截图: {html_path} -> {output_path}")
        print(f"尺寸: {width}x{height}, 完整页面: {full_page}")
        
        return True
    except Exception as e:
        print(f"MCP截图失败: {str(e)}")
        return False


if __name__ == "__main__":
    # 测试图片生成器
    generator = ImageGenerator("./output", "./templates")
    
    test_data = {
        'main_title': '护肤心得分享',
        'subtitle': '让你的肌肤变得更好',
        'summary': '今天要分享我最近学到的护肤心得，包括清洁、保湿和防晒三个方面...',
        'pages': [
            '今天要分享的是我最近学到的一些护肤心得。经过几个月的尝试，我发现了几个非常有效的护肤技巧。',
            '首先是<strong class="title">清洁方面</strong>，选择适合自己肌肤类型的洁面产品非常重要。'
        ]
    }
    
    try:
        images = generator.generate_images(test_data)
        print("生成的图片:")
        for img in images:
            print(f"- {img['filename']} ({img['type']})")
    except Exception as e:
        print(f"测试失败: {str(e)}")
