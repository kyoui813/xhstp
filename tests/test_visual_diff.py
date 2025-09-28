#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
视觉差异测试脚本
用于对比生成的图片与参考图片的像素差异
注意：背景色差异将被忽略，主要对比文字内容
"""

import sys
import argparse
from PIL import Image
import numpy as np


def calculate_text_difference(image1_path, image2_path, background_tolerance=50):
    """
    计算两张图片之间的文字内容差异百分比
    忽略背景色差异，专注于文字内容对比
    
    Args:
        image1_path (str): 第一张图片的路径
        image2_path (str): 第二张图片的路径
        background_tolerance (int): 背景色容差值，默认50
    
    Returns:
        float: 文字内容差异百分比 (0-100)
    """
    try:
        # 打开图片
        img1 = Image.open(image1_path)
        img2 = Image.open(image2_path)
        
        # 转换为RGB模式
        img1 = img1.convert('RGB')
        img2 = img2.convert('RGB')
        
        # 调整尺寸到一致
        if img1.size != img2.size:
            print(f"警告：图片尺寸不一致，正在调整...")
            print(f"图片1尺寸: {img1.size}")
            print(f"图片2尺寸: {img2.size}")
            
            # 使用较小的尺寸
            min_width = min(img1.size[0], img2.size[0])
            min_height = min(img1.size[1], img2.size[1])
            
            img1 = img1.resize((min_width, min_height))
            img2 = img2.resize((min_width, min_height))
            print(f"调整后尺寸: {img1.size}")
        
        # 转换为numpy数组
        arr1 = np.array(img1)
        arr2 = np.array(img2)
        
        # 创建背景遮罩（白色或接近白色的区域）
        # 判断是否为背景色：RGB值都接近255
        bg_mask1 = np.all(arr1 >= (255 - background_tolerance), axis=2)
        bg_mask2 = np.all(arr2 >= (255 - background_tolerance), axis=2)
        
        # 合并背景遮罩（任一图片是背景的地方都忽略）
        bg_mask = bg_mask1 | bg_mask2
        
        # 只对比非背景区域（文字区域）
        text_mask = ~bg_mask
        
        if np.sum(text_mask) == 0:
            print("警告：没有检测到文字内容区域")
            return 0
        
        # 计算文字区域的差异
        text_arr1 = arr1[text_mask]
        text_arr2 = arr2[text_mask]
        
        diff = np.abs(text_arr1.astype(np.float32) - text_arr2.astype(np.float32))
        total_diff = np.sum(diff)
        total_text_pixels = text_arr1.size
        
        # 计算百分比
        diff_percentage = (total_diff / (total_text_pixels * 255)) * 100
        
        print(f"文字区域像素数: {total_text_pixels}")
        print(f"背景区域像素数: {np.sum(bg_mask)}")
        
        return diff_percentage
        
    except Exception as e:
        print(f"错误：无法计算图片差异 - {e}")
        return -1


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='计算两张图片的文字内容差异百分比（忽略背景）')
    parser.add_argument('image1', help='第一张图片的路径')
    parser.add_argument('image2', help='第二张图片的路径')
    parser.add_argument('--threshold', type=float, default=1.0, 
                       help='差异阈值百分比 (默认: 1.0)')
    parser.add_argument('--bg-tolerance', type=int, default=50,
                       help='背景色容差值 (默认: 50)')
    
    args = parser.parse_args()
    
    print(f"正在对比图片文字内容:")
    print(f"  图片1: {args.image1}")
    print(f"  图片2: {args.image2}")
    print(f"  阈值: {args.threshold}%")
    print(f"  背景容差: {args.bg_tolerance}")
    print("-" * 50)
    
    # 计算差异
    diff_percentage = calculate_text_difference(args.image1, args.image2, args.bg_tolerance)
    
    if diff_percentage == -1:
        sys.exit(1)
    
    # 输出结果
    print(f"文字内容差异百分比: {diff_percentage:.4f}%")
    
    if diff_percentage <= args.threshold:
        print(f"✅ 测试通过！差异 {diff_percentage:.4f}% <= 阈值 {args.threshold}%")
        sys.exit(0)
    else:
        print(f"❌ 测试失败！差异 {diff_percentage:.4f}% > 阈值 {args.threshold}%")
        sys.exit(1)


if __name__ == "__main__":
    main()
