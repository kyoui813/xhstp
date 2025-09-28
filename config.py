import os
from pathlib import Path

class Config:
    """应用配置类"""
    
    # 基础配置
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'xiaohongshu-generator-2024'
    
    # 文件路径配置
    BASE_DIR = Path(__file__).parent
    UPLOAD_FOLDER = BASE_DIR / 'uploads'
    OUTPUT_FOLDER = BASE_DIR / 'output'
    TEMPLATES_FOLDER = BASE_DIR / 'templates'
    STATIC_FOLDER = BASE_DIR / 'static'
    
    # API配置
    DEEPSEEK_API_BASE = 'https://api.deepseek.com'
    DEEPSEEK_MODEL = 'deepseek-chat'
    
    # 文件上传限制
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
    
    # 截图配置
    COVER_VIEWPORT = {'width': 540, 'height': 720}
    CONTENT_VIEWPORT = {'width': 1080, 'height': 1440}
    
    @classmethod
    def init_app(cls, app):
        """初始化应用配置"""
        # 确保目录存在
        cls.UPLOAD_FOLDER.mkdir(exist_ok=True)
        cls.OUTPUT_FOLDER.mkdir(exist_ok=True)
        
        # 设置Flask配置
        app.config.from_object(cls)
