"""
图片生成模块
使用Playwright MCP进行HTML截图，生成小红书风格图片
"""

import os
import json
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional
from mcp_interface import capture_screenshot


class ImageGenerator:
    """图片生成器"""
    
    def __init__(self, output_folder: str, templates_folder: str):
        self.output_folder = Path(output_folder)
        self.templates_folder = Path(templates_folder)
        self.output_folder.mkdir(exist_ok=True)
    
    def generate_cover_html(self, main_title: str, subtitle: str, summary: str, banner_path: Optional[str] = None) -> str:
        """生成首页HTML内容"""
        # 读取首页模板
        cover_template_path = self.templates_folder / 'template_cover.html'
        
        if not cover_template_path.exists():
            raise FileNotFoundError(f"首页模板文件不存在: {cover_template_path}")
        
        with open(cover_template_path, 'r', encoding='utf-8') as f:
            template_content = f.read()
        
        # 处理banner图片
        banner_html = ""
        if banner_path and os.path.exists(banner_path):
            # 转换为相对路径或data URL
            banner_html = f'<img id="banner" src="{banner_path}" alt="Banner图片" />'
        else:
            # 使用默认占位符
            banner_html = '<div id="banner" style="background: linear-gradient(45deg, #667eea, #764ba2); height: 300px;"></div>'
        
        # 替换模板变量
        html_content = template_content.replace('{{main_title}}', main_title)
        html_content = html_content.replace('{{subtitle}}', subtitle or 'Add comment')
        html_content = html_content.replace('{{summary}}', summary)
        html_content = html_content.replace('{{banner}}', banner_html)
        
        return html_content
    
    def generate_content_html(self, page_content: str) -> str:
        """生成内容页HTML内容"""
        # 读取内容页模板
        content_template_path = self.templates_folder / 'template_content.html'
        
        if not content_template_path.exists():
            raise FileNotFoundError(f"内容页模板文件不存在: {content_template_path}")
        
        with open(content_template_path, 'r', encoding='utf-8') as f:
            template_content = f.read()
        
        # 替换模板变量
        html_content = template_content.replace('{{body_text}}', page_content)
        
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
    
    def generate_images(self, content_data: Dict, banner_path: Optional[str] = None) -> List[Dict]:
        """生成所有图片"""
        generated_images = []
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        main_title = content_data['main_title']
        
        # 清理标题中的特殊字符，用于文件名
        safe_title = "".join(c for c in main_title if c.isalnum() or c in (' ', '-', '_')).rstrip()
        safe_title = safe_title.replace(' ', '_')[:20]  # 限制长度
        
        try:
            # 1. 生成首页
            cover_html = self.generate_cover_html(
                content_data['main_title'],
                content_data.get('subtitle', ''),
                content_data['summary'],
                banner_path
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
            
            # 2. 生成内容页
            for i, page_content in enumerate(content_data['pages'], 1):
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
                    True  # 内容页需要fullPage显示圆角容器
                )
                
                if content_success:
                    generated_images.append({
                        'type': 'content',
                        'filename': content_image_filename,
                        'url': f'/output/{content_image_filename}',
                        'page_number': i
                    })
            
            # 清理临时HTML文件
            self.cleanup_temp_files(timestamp)
            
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
