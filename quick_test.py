#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import os
from pathlib import Path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from image_generator import ImageGenerator
try:
    from ai_processor import AIContentProcessor
except Exception:
    AIContentProcessor = None
from math import ceil
from config import Config

def quick_test():
    """快速测试 - 直接生成图片"""
    
    print("=" * 80)
    print("快速测试 - 生成测试图片")
    print("=" * 80)
    
    # 更长的测试内容 - 确保能分成多页
    test_content = """    在喧嚣的世界里，我们总是被各种声音包围着。工作的压力、生活的琐碎、人际关系的复杂，让我们时常感到疲惫和迷茫。每一天，我们都在为了生活而奔波，为了梦想而奋斗，却很少有时间停下来，听听自己内心的声音。

    但是，我们是否曾经想过，在这个快节奏的时代里，为自己留一盏<strong class="highlight">温柔的灯</strong>？这盏灯，不是照亮别人，而是温暖自己。它不需要多么明亮，不需要多么华丽，只需要能够在我们疲惫的时候，给我们一丝温暖和安慰。

    当我们<strong class="title">学会独处</strong>，学会倾听内心的声音，学会在忙碌中寻找片刻的宁静，我们就会发现，原来生活可以如此美好。独处不是孤独，而是一种能力，一种与自己对话的能力，一种在喧嚣中保持内心平静的能力。

    每一段文字都应该有清晰的段落间距，这样阅读起来才会更加舒适。让我们看看这个效果是否达到了预期。文字之间的间距，就像人与人之间的距离，太近了会让人感到压抑，太远了又会让人感到疏离，只有恰到好处的距离，才能让人感到舒适和自然。

    如果段落间距不够明显，我们可能需要调整CSS样式或者检查HTML结构是否正确。这就像生活中的很多细节一样，看似微不足道，但却能影响整体的感受和体验。细节决定成败，这句话在设计和生活中都同样适用。

    生活就像一本书，每一页都记录着我们的成长和感悟。有些页面充满了欢笑和快乐，有些页面则写满了泪水和痛苦。但正是这些不同的页面，构成了我们完整的人生故事。学会在忙碌中寻找平衡，在压力中保持内心的宁静，这就是生活的智慧。

    在这个信息爆炸的时代，我们每天都会接收到大量的信息，但真正能够触动我们内心的，往往是那些简单而真挚的话语。就像一盏温柔的灯，不需要多么明亮，只需要能够照亮我们前行的路，温暖我们疲惫的心。

    愿我们都能在这个喧嚣的世界里，找到属于自己的那一盏温柔的灯，照亮前行的路，温暖自己的心。无论生活多么艰难，无论前路多么坎坷，只要我们心中有光，就能找到前进的方向。

    最后，让我们记住，生活不是一场竞赛，而是一场旅行。重要的不是到达终点的速度，而是沿途的风景和内心的感受。学会享受过程，学会珍惜当下，学会在平凡中发现美好，这就是生活的真谛。

    人生就像一场马拉松，不是短跑。我们需要的是持久的耐力，而不是一时的爆发力。在这个快节奏的社会里，学会慢下来，学会等待，学会耐心，这些品质比什么都重要。

    真正的智慧不在于知道多少，而在于知道什么时候该说什么，什么时候该保持沉默。真正的勇气不在于无所畏惧，而在于面对恐惧时依然能够前行。

    每一个选择都有其后果，每一个决定都会影响我们的未来。因此，在做决定的时候，我们需要深思熟虑，权衡利弊，做出最适合自己的选择。

    时间是最公平的，每个人一天都只有24小时。关键在于我们如何利用这24小时。是让时间支配我们，还是我们支配时间，这决定了我们人生的高度。

    成功不是终点，失败也不是末日。真正重要的是我们在追求目标的过程中学到了什么，成长了多少。每一次挫折都是成长的机会，每一次失败都是成功的垫脚石。"""

    # 初始化图片生成器和AI处理器
    image_generator = ImageGenerator(Config.OUTPUT_FOLDER, Config.TEMPLATES_FOLDER)
    
    print("1. 使用测试数据直接生成图片...")
    
    # 直接使用测试数据，跳过AI处理
    print("  使用测试数据直接生成图片...")
    
    # 手动处理测试数据：添加段落缩进和样式
    processed_content = test_content
    
    # 精准的“按行数 + 每行字符数”分页，计入空行，不截断段落
    print("  按行数和每行字符数分页...")
    CHARS_PER_LINE = 27
    LINES_PER_PAGE = 20  # 保守，避免底部被截断

    def lines_needed_for_paragraph(paragraph: str) -> int:
        # 去掉首尾空白，按字符数估算需要的行数
        clean = paragraph.strip().replace(' ', '')
        if not clean:
            return 1
        return max(1, ceil(len(clean) / CHARS_PER_LINE))

    paragraphs = [p for p in processed_content.split('\n\n') if p.strip()]
    page_contents: list[str] = []
    current_page = ""
    used_lines = 0

    for paragraph in paragraphs:
        need = lines_needed_for_paragraph(paragraph)
        # 段落间空行也计 1 行
        add_blank = 1 if current_page else 0
        if used_lines + add_blank + need <= LINES_PER_PAGE:
            current_page = current_page + ("\n\n" if current_page else "") + paragraph
            used_lines += add_blank + need
        else:
            if current_page:
                page_contents.append(current_page)
            current_page = paragraph
            used_lines = lines_needed_for_paragraph(paragraph)

    if current_page:
        page_contents.append(current_page)

    print(f"  分页结果: {len(page_contents)}页")
    for i, page in enumerate(page_contents):
        print(f"  第{i+1}页: {len([p for p in page.split('\n\n') if p.strip()])}个段落")
    
    # 生成每页的图片
    for i, page_content in enumerate(page_contents, 1):
        print(f"{i+1}. 生成第{i}页内容页图片...")
        html_content = image_generator.generate_content_html(page_content)
        html_path = image_generator.save_temp_html(html_content, f"quick_test_content_page{i}")
        image_path = Config.OUTPUT_FOLDER / f"quick_test_content_page{i}.png"
        
        success = image_generator.capture_screenshot_with_playwright(
            html_path,
            str(image_path),
            Config.CONTENT_VIEWPORT['width'],
            Config.CONTENT_VIEWPORT['height'],
            full_page=False
        )
        
        if success:
            print(f"  第{i}页图片生成成功: {image_path}")
        else:
            print(f"  第{i}页图片生成失败")
    
    print("5. 生成首页图片...")
    
    # 生成首页HTML
    cover_html = image_generator.generate_cover_html(
        main_title="在喧嚣世界里为自己留一盏温柔的灯",
        subtitle="💬 Add comment", 
        summary="在这个快节奏的时代里，学会为自己留一盏温柔的灯，学会独处，学会倾听内心的声音，在忙碌中寻找片刻的宁静。",
        banner_path=None,
        avatar_path=None
    )
    
    # 保存首页HTML文件
    cover_html_path = image_generator.save_temp_html(cover_html, "quick_test_cover")
    
    # 生成首页图片
    cover_image_path = Config.OUTPUT_FOLDER / "quick_test_cover.png"
    cover_success = image_generator.capture_screenshot_with_playwright(
        cover_html_path,
        str(cover_image_path),
        Config.COVER_VIEWPORT['width'],
        Config.COVER_VIEWPORT['height'],
        full_page=False
    )
    
    if cover_success:
        print(f"  首页图片生成成功: {cover_image_path}")
    else:
        print("  首页图片生成失败")
    
    print("=" * 80)
    print("快速测试完成！")
    print("=" * 80)
    print("生成的图片文件：")
    # 动态显示生成的页面
    for i in range(1, len(page_contents) + 1):
        image_path = Config.OUTPUT_FOLDER / f"quick_test_content_page{i}.png"
        print(f"- 第{i}页内容: {image_path}")
    print(f"- 首页: {cover_image_path}")
    print("\n你可以直接查看这些PNG图片文件来检查效果：")
    print("- 检查段落缩进是否一致（4个空格）")
    print("- 检查段落间距是否明显（双换行符）")
    print("- 检查HTML标签是否正确渲染")
    print("- 检查页面高度是否符合3:4比例")
    print("- 检查3页内容是否合理分配")

if __name__ == "__main__":
    quick_test()
