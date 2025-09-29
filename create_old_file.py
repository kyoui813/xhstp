from pathlib import Path
import os
import time

def create_old_test_file(days_old=3):
    """创建指定天数前的测试文件"""
    
    # 确保output文件夹存在
    output_folder = Path('output')
    output_folder.mkdir(exist_ok=True)
    
    # 创建测试文件
    test_file = output_folder / f'test_old_image_{days_old}days.png'
    
    # 写入一些测试数据（模拟PNG文件）
    test_content = b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x02\x00\x00\x00\x90wS\xde'
    test_file.write_bytes(test_content)
    
    # 计算指定天数前的时间戳
    old_time = time.time() - (days_old * 24 * 60 * 60)
    
    # 修改文件的访问时间和修改时间为指定天数前
    os.utime(test_file, (old_time, old_time))
    
    print(f"已创建测试文件: {test_file}")
    print(f"文件修改时间: {time.ctime(os.path.getmtime(test_file))}")
    print(f"当前时间: {time.ctime()}")
    print(f"时间差: {int((time.time() - os.path.getmtime(test_file)) / (24 * 60 * 60))} 天前")
    
    return test_file

def test_cleanup():
    """测试自动清理功能"""
    from image_generator import ImageGenerator
    
    print("\n开始测试自动清理功能...")
    generator = ImageGenerator('output', 'templates')
    generator.auto_cleanup_old_images(2)
    
    print("清理完成！")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        days = int(sys.argv[1])
    else:
        days = 3
    
    print(f"创建 {days} 天前的测试文件...")
    create_old_test_file(days)
    
    # 询问是否测试清理功能
    response = input("\n是否测试自动清理功能？(y/n): ")
    if response.lower() in ['y', 'yes', '是']:
        test_cleanup()
