"""
AI内容处理模块
使用DeepSeek API进行智能文本处理，包括分段、高亮和分页
"""

import requests
import re
import json
from typing import List, Dict, Tuple


class AIContentProcessor:
    """AI内容处理器"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.api_base = "https://api.deepseek.com"
        self.model = "deepseek-chat"
        
    def _call_deepseek_api(self, messages: List[Dict], max_tokens: int = 1000) -> str:
        """调用DeepSeek API"""
        try:
            headers = {
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            }
            
            data = {
                'model': self.model,
                'messages': messages,
                'max_tokens': max_tokens,
                'temperature': 0.7
            }
            
            response = requests.post(
                f"{self.api_base}/chat/completions",
                headers=headers,
                json=data,
                timeout=120  # 增加到120秒超时
            )
            
            if response.status_code == 200:
                result = response.json()
                return result['choices'][0]['message']['content'].strip()
            else:
                raise Exception(f"API调用失败: {response.status_code}")
                
        except requests.exceptions.Timeout:
            raise Exception("DeepSeek API调用超时，请检查网络连接或稍后重试")
        except requests.exceptions.ConnectionError:
            raise Exception("无法连接到DeepSeek API，请检查网络连接")
        except Exception as e:
            raise Exception(f"DeepSeek API调用错误: {str(e)}")
    
    def generate_summary(self, body_text: str) -> str:
        """生成智能摘要 - 约120字符的引言"""
        prompt = f"""
请为以下正文内容生成一段约120字符的、流畅且吸引人的"引言摘要"。
要求：
1. 语义完整，不能是生硬截断的句子
2. 吸引读者继续阅读
3. 概括文章核心内容
4. 符合小红书风格，活泼有趣

正文内容：
{body_text}

请直接返回引言摘要，不要其他说明：
"""
        
        messages = [
            {"role": "user", "content": prompt}
        ]
        
        return self._call_deepseek_api(messages, max_tokens=200)
    
    def _split_long_paragraph(self, paragraph: str, max_chars: int) -> List[str]:
        """分割过长的段落"""
        if len(paragraph) <= max_chars:
            return [paragraph]
        
        # 按句子分割
        sentences = []
        current_sentence = ""
        
        for char in paragraph:
            current_sentence += char
            # 在句号、问号、感叹号处分割
            if char in ['。', '！', '？', '；']:
                sentences.append(current_sentence.strip())
                current_sentence = ""
        
        # 处理最后一个句子
        if current_sentence.strip():
            sentences.append(current_sentence.strip())
        
        # 合并短句子，确保不超过最大长度
        result = []
        current_paragraph = ""
        
        for sentence in sentences:
            if len(current_paragraph + sentence) <= max_chars:
                current_paragraph += sentence
            else:
                if current_paragraph:
                    result.append(current_paragraph)
                current_paragraph = sentence
        
        if current_paragraph:
            result.append(current_paragraph)
        
        return result
    
    def smart_paragraph_split(self, text: str, max_chars_per_paragraph: int = 200) -> str:
        """智能分段 - 如果文本没有换行符，则智能插入换行符，并限制段落字数"""
        # 检查是否包含换行符
        if '\n' in text:
            # 如果已有换行符，在段落之间增加一个换行
            paragraphs = text.split('\n')
            # 过滤空段落，为每个段落添加统一的缩进（两个汉字大小的空格）
            non_empty_paragraphs = []
            for p in paragraphs:
                if p.strip():  # 只处理非空段落
                    # 移除原有空格，然后添加统一的4个空格缩进（两个汉字大小）
                    clean_paragraph = p.strip()
                    
                    # 检查段落长度，如果超过限制则分割
                    if len(clean_paragraph) > max_chars_per_paragraph:
                        # 按句子分割长段落
                        split_paragraphs = self._split_long_paragraph(clean_paragraph, max_chars_per_paragraph)
                        for split_p in split_paragraphs:
                            indented_paragraph = '    ' + split_p  # 4个空格
                            non_empty_paragraphs.append(indented_paragraph)
                    else:
                        indented_paragraph = '    ' + clean_paragraph  # 4个空格
                        non_empty_paragraphs.append(indented_paragraph)
            return '\n\n'.join(non_empty_paragraphs)
        
        prompt = f"""
请分析以下文本的语义和逻辑，在合适的位置插入换行符来分段。
要求：
1. 保持原文内容不变，只添加换行符
2. 按照逻辑和语义进行分段
3. 每段长度适中，便于阅读
4. 符合中文阅读习惯
5. 段落之间使用双换行符分隔（\n\n）
6. 每个段落开头添加4个空格（两个汉字大小的缩进）

原文：
{text}

请直接返回分段后的文本：
"""
        
        messages = [
            {"role": "user", "content": prompt}
        ]
        
        result = self._call_deepseek_api(messages, max_tokens=1500)
        return result
    
    def add_text_styling(self, text: str) -> str:
        """添加文字样式处理 - 标题加粗和重点高亮"""
        prompt = f"""
请为以下文本添加HTML标签来实现样式效果：

样式规则：
1. 标题加粗 (<strong class="title">)：
   - 文档主标题和副标题
   - 章节标题（如"1.复杂性:"、"2.关键性:"等）
   - 列表项标题
   - 结构化的标识性文字

2. 重点高亮 (<strong class="highlight">)：
   - 核心关键词和重要概念
   - 关键动作和操作步骤
   - 重要结果和效果描述
   - 需要特别强调的具体内容
   - 每段建议1-3处高亮，避免过度使用

处理原则：
- 标题类、结构化文字优先使用title类（黑色加粗）
- 内容类、强调性文字使用highlight类（红色高亮）
- 保持语义完整性和可读性
- 只添加HTML标签，不改变原文内容
- 确保HTML标签正确闭合，避免显示错误
- 段落之间保持双换行符分隔

原文：
{text}

请直接返回处理后的文本：
"""
        
        messages = [
            {"role": "user", "content": prompt}
        ]
        
        result = self._call_deepseek_api(messages, max_tokens=2000)
        
        # 清理可能出现的HTML标签显示问题
        import re
        # 移除可能出现的错误HTML标签
        result = re.sub(r'\[…html\]', '', result)
        result = re.sub(r'\[html\]', '', result)
        # 确保HTML标签正确闭合
        result = re.sub(r'<strong class="([^"]*)"([^>]*)>([^<]*)</strong>', r'<strong class="\1"\2>\3</strong>', result)
        
        return result
    
    def smart_pagination(self, text: str, max_chars_per_page: int = 220) -> List[str]:
        """智能分页 - 按照段落进行分页，确保段落完整性"""
        # 按段落分割
        paragraphs = text.split('\n\n')
        pages = []
        current_page = ""
        
        for paragraph in paragraphs:
            paragraph = paragraph.strip()
            if not paragraph:
                continue
                
            # 检查加上这个段落是否超过限制
            test_content = current_page + ('\n\n' if current_page else '') + paragraph
            
            # 计算实际字符数（去除HTML标签）
            clean_test = re.sub(r'<[^>]+>', '', test_content)
            
            if len(clean_test) <= max_chars_per_page:
                # 段落可以完整放入当前页
                current_page = test_content
            else:
                # 段落不能完整放入当前页
                if current_page:
                    # 保存当前页，将段落移到下一页
                    pages.append(current_page)
                    current_page = paragraph
                else:
                    # 单段落就超过限制，强制分页
                    pages.append(paragraph)
                    current_page = ""
        
        # 添加最后一页
        if current_page:
            pages.append(current_page)
        
        return pages
    
    def smart_pagination_by_height(self, text: str, templates_folder: str, output_folder: str) -> List[str]:
        """智能分页 - 按照实际渲染高度进行分页，确保段落完整性"""
        try:
            from image_generator import ImageGenerator
            import tempfile
            import os
            
            # 创建临时图片生成器用于测量
            temp_generator = ImageGenerator(output_folder, templates_folder)
            
            # 按段落分割文本，确保段落完整性
            paragraphs = text.split('\n\n')
            pages = []
            current_page = ""
            
            # 内容页的固定尺寸
            CONTENT_WIDTH = 1080
            CONTENT_HEIGHT = 1440
            # 去掉内边距后，可用高度增加
            CONTENT_PADDING_TOP = 0
            CONTENT_PADDING_BOTTOM = 0
            CONTENT_PADDING_LEFT = 0
            CONTENT_PADDING_RIGHT = 0
            # 实际可用内容区域高度（现在占满整个视口）
            AVAILABLE_HEIGHT = CONTENT_HEIGHT
            
            print(f"开始按高度分页（按段落），可用内容高度: {AVAILABLE_HEIGHT}px")
            
            for paragraph in paragraphs:
                paragraph = paragraph.strip()
                if not paragraph:
                    continue
                
                # 测试添加这个段落后的内容
                test_content = current_page + ('\n\n' if current_page else '') + paragraph
                
                # 测量这个内容的实际高度
                content_height = self._measure_content_height(test_content, temp_generator)
                
                print(f"测试内容高度: {content_height}px, 可用高度: {AVAILABLE_HEIGHT}px")
                
                if content_height <= AVAILABLE_HEIGHT:
                    # 高度合适，段落可以完整放入当前页
                    current_page = test_content
                else:
                    # 高度超限，段落不能完整放入当前页
                    if current_page:
                        # 保存当前页，将段落移到下一页
                        pages.append(current_page)
                        current_page = paragraph
                    else:
                        # 单段落就超过限制，强制分页
                        pages.append(paragraph)
                        current_page = ""
            
            # 添加最后一页
            if current_page:
                pages.append(current_page)
            
            print(f"按高度分页完成，共生成 {len(pages)} 页")
            return pages
            
        except Exception as e:
            print(f"按高度分页失败，回退到字符数分页: {str(e)}")
            # 如果高度分页失败，回退到原来的字符数分页
            return self.smart_pagination(text, max_chars_per_page=220)
    
    def _measure_content_height(self, content: str, generator) -> int:
        """测量HTML内容的实际渲染高度"""
        try:
            import tempfile
            import os
            from pathlib import Path
            
            # 生成临时HTML文件
            html_content = generator.generate_content_html(content)
            
            # 创建临时文件
            with tempfile.NamedTemporaryFile(mode='w', suffix='.html', delete=False, encoding='utf-8') as f:
                f.write(html_content)
                temp_html_path = f.name
            
            try:
                # 使用Playwright测量高度
                height = self._measure_html_height_with_playwright(temp_html_path)
                return height
            finally:
                # 清理临时文件
                if os.path.exists(temp_html_path):
                    os.unlink(temp_html_path)
                    
        except Exception as e:
            print(f"测量内容高度失败: {str(e)}")
            # 如果测量失败，使用更精确的估算值
            return self._estimate_content_height_precise_from_text(content)
    
    def _measure_html_height_with_playwright(self, html_file_path: str) -> int:
        """使用Playwright测量HTML文件的实际渲染高度"""
        try:
            # 尝试使用Playwright MCP进行实际高度测量
            try:
                from mcp_interface import measure_content_height
                height = measure_content_height(html_file_path)
                if height > 0:
                    print(f"Playwright测量高度成功: {height}px")
                    return height
            except ImportError:
                print("MCP接口不可用，使用估算方法")
            except Exception as e:
                print(f"MCP高度测量失败: {str(e)}")
            
            # 回退到精确估算方法
            return self._estimate_content_height_precise(html_file_path)
            
        except Exception as e:
            print(f"高度测量完全失败: {str(e)}")
            # 最终回退到简单估算
            return 800  # 默认估算高度
    
    def smart_pagination_by_visual_height(self, text: str, templates_folder: str, output_folder: str) -> List[str]:
        """智能分页 - 按照实际视觉高度进行分页（使用Playwright MCP）"""
        try:
            from image_generator import ImageGenerator
            import tempfile
            import os
            
            # 创建临时图片生成器用于测量
            temp_generator = ImageGenerator(output_folder, templates_folder)
            
            # 按段落分割文本，确保段落完整性
            paragraphs = text.split('\n\n')
            pages = []
            current_page = ""
            
            # 内容页的固定尺寸
            CONTENT_WIDTH = 1080
            CONTENT_HEIGHT = 1440
            # 去掉内边距后，可用高度增加
            CONTENT_PADDING_TOP = 0
            CONTENT_PADDING_BOTTOM = 0
            # 实际可用内容区域高度（现在占满整个视口）
            AVAILABLE_HEIGHT = CONTENT_HEIGHT
            
            print(f"开始按视觉高度分页（按段落），可用内容高度: {AVAILABLE_HEIGHT}px")
            
            for paragraph in paragraphs:
                paragraph = paragraph.strip()
                if not paragraph:
                    continue
                
                # 测试添加这个段落后的内容
                test_content = current_page + ('\n\n' if current_page else '') + paragraph
                
                # 使用Playwright MCP实际测量高度
                visual_height = self._measure_visual_height_with_mcp(test_content, temp_generator)
                
                print(f"测试内容视觉高度: {visual_height}px, 可用高度: {AVAILABLE_HEIGHT}px")
                
                if visual_height <= AVAILABLE_HEIGHT:
                    # 高度合适，段落可以完整放入当前页
                    current_page = test_content
                else:
                    # 高度超限，段落不能完整放入当前页
                    if current_page:
                        # 保存当前页，将段落移到下一页
                        pages.append(current_page)
                        current_page = paragraph
                    else:
                        # 单段落就超过限制，强制分页
                        pages.append(paragraph)
                        current_page = ""
            
            # 添加最后一页
            if current_page:
                pages.append(current_page)
            
            print(f"按视觉高度分页完成，共生成 {len(pages)} 页")
            return pages
            
        except Exception as e:
            print(f"按视觉高度分页失败，回退到估算高度分页: {str(e)}")
            # 如果视觉高度分页失败，回退到估算高度分页
            return self.smart_pagination_by_height(text, templates_folder, output_folder)
    
    def _measure_visual_height_with_mcp(self, content: str, generator) -> int:
        """使用Playwright MCP测量内容的实际视觉高度"""
        try:
            import tempfile
            import os
            
            # 生成临时HTML文件
            html_content = generator.generate_content_html(content)
            
            # 创建临时文件
            with tempfile.NamedTemporaryFile(mode='w', suffix='.html', delete=False, encoding='utf-8') as f:
                f.write(html_content)
                temp_html_path = f.name
            
            try:
                # 使用Playwright MCP实际测量高度
                from mcp_interface import measure_content_height
                height = measure_content_height(temp_html_path)
                
                if height > 0:
                    print(f"MCP测量视觉高度成功: {height}px")
                    return height
                else:
                    print("MCP测量失败，使用估算方法")
                    return self._estimate_content_height_precise_from_text(content)
                    
            finally:
                # 清理临时文件
                if os.path.exists(temp_html_path):
                    os.unlink(temp_html_path)
                    
        except Exception as e:
            print(f"MCP视觉高度测量失败: {str(e)}")
            # 如果MCP测量失败，使用估算值
            return self._estimate_content_height_precise_from_text(content)
    
    def _estimate_content_height_precise_from_text(self, text: str) -> int:
        """从文本内容直接估算渲染高度"""
        try:
            # 基于实际CSS样式进行精确估算
            # 内容页样式：
            # - 字体大小：42px
            # - 行高：1.6
            # - 字间距：1px
            # - 容器宽度：1080px - 100px(正文内边距) = 980px
            # - 每行高度：42 * 1.6 = 67.2px
            
            # 计算每行可容纳的字符数
            # 中文字符宽度约等于字体大小，英文字符宽度约为字体大小的0.6倍
            # 假设平均字符宽度为42px，每行可容纳：980 / 42 ≈ 23个字符
            
            lines = text.split('\n')
            total_height = 0
            
            for line in lines:
                if line.strip():
                    # 计算这行文字需要多少行显示
                    chars_per_line = 23  # 基于980px可用宽度
                    line_count = max(1, len(line) // chars_per_line + (1 if len(line) % chars_per_line > 0 else 0))
                    total_height += line_count * 67.2  # 每行67.2px
                else:
                    # 空行，给一些间距
                    total_height += 20
            
            return int(total_height)
            
        except Exception as e:
            print(f"文本高度估算失败: {str(e)}")
            return 800

    def _estimate_content_height_precise(self, html_file_path: str) -> int:
        """精确估算HTML内容的渲染高度"""
        try:
            # 读取HTML文件内容
            with open(html_file_path, 'r', encoding='utf-8') as f:
                html_content = f.read()
            
            # 提取文本内容（去除HTML标签）
            import re
            text_content = re.sub(r'<[^>]+>', '', html_content)
            
            # 基于实际CSS样式进行精确估算
            # 内容页样式：
            # - 字体大小：42px
            # - 行高：1.6
            # - 字间距：1px
            # - 容器宽度：1080px - 100px(左右内边距) = 980px
            # - 每行高度：42 * 1.6 = 67.2px
            
            # 计算每行可容纳的字符数
            # 中文字符宽度约等于字体大小，英文字符宽度约为字体大小的0.6倍
            # 假设平均字符宽度为42px，每行可容纳：980 / 42 ≈ 23个字符
            
            lines = text_content.split('\n')
            total_height = 0
            
            for line in lines:
                if line.strip():
                    # 计算这行文字需要多少行显示
                    chars_per_line = 23  # 基于980px可用宽度
                    line_count = max(1, len(line) // chars_per_line + (1 if len(line) % chars_per_line > 0 else 0))
                    total_height += line_count * 67.2  # 每行67.2px
                else:
                    # 空行，给一些间距
                    total_height += 20
            
            print(f"精确估算高度: {total_height}px")
            return int(total_height)
            
        except Exception as e:
            print(f"精确估算失败: {str(e)}")
            return 800
    
    def process_content(self, main_title: str, subtitle: str, body_text: str, templates_folder: str = None, output_folder: str = None, max_chars_per_paragraph: int = 200) -> Dict:
        """完整的内容处理流程"""
        try:
            # 1. 生成智能摘要（用于首页）
            summary = self.generate_summary(body_text)
            
            # 2. 智能分段，限制段落字数
            segmented_text = self.smart_paragraph_split(body_text, max_chars_per_paragraph)
            
            # 3. 添加文字样式
            styled_text = self.add_text_styling(segmented_text)
            
            # 4. 智能分页 - 优先使用按视觉高度分页，如果失败则回退到估算高度分页，最后回退到字符数分页
            if templates_folder and output_folder:
                try:
                    # 优先使用真正的视觉高度分页（使用Playwright MCP）
                    pages = self.smart_pagination_by_visual_height(styled_text, templates_folder, output_folder)
                    print("使用按视觉高度分页成功")
                except Exception as e:
                    print(f"按视觉高度分页失败，回退到估算高度分页: {str(e)}")
                    try:
                        # 回退到估算高度分页
                        pages = self.smart_pagination_by_height(styled_text, templates_folder, output_folder)
                        print("使用按估算高度分页成功")
                    except Exception as e2:
                        print(f"按估算高度分页失败，回退到字符数分页: {str(e2)}")
                        pages = self.smart_pagination(styled_text, max_chars_per_page=220)
            else:
                # 如果没有提供模板和输出文件夹路径，使用字符数分页
            pages = self.smart_pagination(styled_text, max_chars_per_page=220)
            
            return {
                'success': True,
                'main_title': main_title,
                'subtitle': subtitle,
                'summary': summary,
                'pages': pages,  # 恢复分页数组
                'total_pages': len(pages)
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

    def generate_inspiration(self, inspiration_type: str) -> Dict:
        """生成创作灵感内容"""
        try:
            # 根据类型生成不同的提示词
            prompt_templates = {
                '美妆心得': {
                    'main_prompt': '请生成一篇小红书风格的美妆心得内容，要求：',
                    'requirements': '''
1. 主标题：简洁有力，10-20字，突出美妆技巧或心得
2. 副标题：补充说明，增加吸引力，10个字以内，可选
3. 正文：500-800字，包含具体的美妆技巧、产品推荐、使用心得
4. 语言风格：亲切自然，像在和朋友分享，多用感叹号、emoji
5. 内容结构：开头吸引注意，中间分享干货，结尾总结升华
6. 小红书特色：真实体验、实用技巧、情感共鸣
                    '''
                },
                '情感智慧': {
                    'main_prompt': '请生成一篇小红书风格的情感智慧分享内容，要求：',
                    'requirements': '''
1. 主标题：引人深思，10-20字，触动情感共鸣
2. 副标题：补充说明，增加吸引力，10个字以内，可选
3. 正文：500-800字，分享情感智慧、人生感悟、关系处理经验
4. 语言风格：温暖治愈，有哲理但不说教，多用比喻和故事
5. 内容结构：从具体经历出发，总结人生道理，给予温暖建议
6. 小红书特色：真实感悟、情感共鸣、治愈系内容
                    '''
                },
                '养生之道': {
                    'main_prompt': '请生成一篇小红书风格的养生之道分享内容，要求：',
                    'requirements': '''
1. 主标题：健康实用，10-20字，突出养生方法或健康理念
2. 副标题：补充说明，增加吸引力，10个字以内，可选
3. 正文：500-800字，分享具体的养生方法、健康习惯、食疗建议
4. 语言风格：专业但易懂，温和亲切，强调实用性和可操作性
5. 内容结构：问题引入，方法分享，效果说明，注意事项
6. 小红书特色：实用养生、健康生活、科学方法
                    '''
                },
                '商业洞察': {
                    'main_prompt': '请生成一篇小红书风格的商业洞察分享内容，要求：',
                    'requirements': '''
1. 主标题：职场智慧，10-20字，突出商业思维或职场经验
2. 副标题：补充说明，增加吸引力，10个字以内，可选
3. 正文：500-800字，分享商业思维、职场经验、创业心得、理财观念
4. 语言风格：专业但接地气，有干货有故事，实用性强
5. 内容结构：案例引入，思维分析，方法论总结，行动建议
6. 小红书特色：职场干货、商业思维、成长经验
                    '''
                },
                '心灵疗愈': {
                    'main_prompt': '请生成一篇小红书风格的心灵疗愈分享内容，要求：',
                    'requirements': '''
1. 主标题：温暖治愈，10-20字，突出内心平静或自我关爱
2. 副标题：补充说明，增加吸引力，10个字以内，可选
3. 正文：500-800字，分享心灵疗愈、情绪管理、自我关爱、内心成长
4. 语言风格：温暖治愈，温柔细腻，有共鸣有力量，多用比喻和故事
5. 内容结构：情感共鸣，疗愈方法，内心感悟，温暖建议
6. 小红书特色：真实感悟、情感共鸣、治愈系内容
                    '''
                }
            }
            
            # 检查是否为自定义主题
            if inspiration_type not in prompt_templates:
                # 自定义主题处理
                template = {
                    'main_prompt': f'请生成一篇小红书风格的"{inspiration_type}"分享内容，要求：',
                    'requirements': f'''
1. 主标题：吸引眼球，10-20字，突出{inspiration_type}的核心价值
2. 副标题：补充说明，增加吸引力，10个字以内，可选
3. 正文：500-800字，围绕"{inspiration_type}"主题分享实用内容、经验心得、技巧方法
4. 语言风格：亲切自然，像在和朋友分享，多用感叹号、emoji
5. 内容结构：开头吸引注意，中间分享干货，结尾总结升华
6. 小红书特色：真实体验、实用技巧、情感共鸣
7. 主题相关性：内容必须紧密围绕"{inspiration_type}"展开
                    '''
                }
            else:
                template = prompt_templates[inspiration_type]
            
            # 构建完整的提示词
            full_prompt = f"""
{template['main_prompt']}
{template['requirements']}

请严格按照以下JSON格式返回结果：
{{
    "main_title": "主标题内容",
    "subtitle": "副标题内容（可选）",
    "body_text": "正文内容，保持段落结构，使用换行符分隔段落"
}}

注意：
- 正文内容要有小红书风格，语言亲切自然
- 包含具体的方法、技巧或经验分享
- 适当使用emoji和感叹号
- 内容要有实用性和可读性
- 确保JSON格式正确，不要包含其他文字
            """
            
            messages = [
                {
                    "role": "user",
                    "content": full_prompt
                }
            ]
            
            response = self._call_deepseek_api(messages, max_tokens=1500)
            
            if not response:
                return {
                    'success': False,
                    'error': 'API调用失败'
                }
            
            # 解析JSON响应
            try:
                # 清理响应内容，提取JSON部分
                response = response.strip()
                if response.startswith('```json'):
                    response = response[7:]
                if response.endswith('```'):
                    response = response[:-3]
                
                result = json.loads(response)
                
                # 验证必要字段
                if 'main_title' not in result or 'body_text' not in result:
                    return {
                        'success': False,
                        'error': '返回内容格式不正确'
                    }
                
                return {
                    'success': True,
                    'main_title': result.get('main_title', ''),
                    'subtitle': result.get('subtitle', ''),
                    'body_text': result.get('body_text', '')
                }
                
            except json.JSONDecodeError as e:
                return {
                    'success': False,
                    'error': f'JSON解析失败: {str(e)}'
                }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }


def test_ai_processor():
    """测试AI处理器功能"""
    # 这是一个测试函数，实际使用时需要有效的API密钥
    api_key = "your-api-key-here"
    processor = AIContentProcessor(api_key)
    
    test_text = """
今天要分享的是我最近学到的一些护肤心得。经过几个月的尝试，我发现了几个非常有效的护肤技巧。
首先是清洁方面，选择适合自己肌肤类型的洁面产品非常重要。我之前一直用皂基洁面，后来换成氨基酸洁面后，肌肤状态明显改善了很多。
其次是保湿，这是护肤的基础步骤。无论什么肌肤类型，都需要做好保湿工作。我现在每天早晚都会用不同的保湿产品。
最后是防晒，这是最容易被忽视但又最重要的步骤。即使在室内，紫外线依然会对肌肤造成伤害，所以一年四季都要坚持防晒。
"""
    
    result = processor.process_content("护肤心得分享", "让你的肌肤变得更好", test_text)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    test_ai_processor()
