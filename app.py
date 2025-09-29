"""
小红书风格图文批量生成器 - Flask Web应用
产品级别的现代化Web应用，支持AI智能内容处理和图片生成
"""

import os
import json
import uuid
import requests
from pathlib import Path
from datetime import datetime
from werkzeug.utils import secure_filename
from flask import Flask, render_template, request, jsonify, send_from_directory, flash, redirect, url_for, make_response

from config import Config
from ai_processor import AIContentProcessor
from image_generator import ImageGenerator

app = Flask(__name__)
Config.init_app(app)

# 启动时自动清理过期图片
def startup_cleanup():
    """应用启动时清理过期图片"""
    try:
        from image_generator import ImageGenerator
        generator = ImageGenerator(Config.OUTPUT_FOLDER, 'templates')
        generator.auto_cleanup_old_images(2)
    except Exception as e:
        print(f"启动清理失败: {str(e)}")

# 执行启动清理
startup_cleanup()

def allowed_file(filename):
    """检查文件扩展名是否允许"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

def validate_deepseek_api_key(api_key):
    """验证DeepSeek API密钥"""
    try:
        headers = {
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json'
        }
        
        # 尝试调用模型列表API进行验证
        response = requests.get(
            f"{app.config['DEEPSEEK_API_BASE']}/models",
            headers=headers,
            timeout=10
        )
        
        return response.status_code == 200
    except Exception as e:
        app.logger.error(f"API密钥验证失败: {str(e)}")
        return False

@app.route('/')
def index():
    """首页路由 - 显示表单界面"""
    # 为匿名用户分配稳定的 uid Cookie，用于区分并覆盖其头像文件
    uid = request.cookies.get('uid')
    if not uid:
        uid = uuid.uuid4().hex
        resp = make_response(render_template('index.html'))
        # 两年有效期，HttpOnly，限制跨站
        resp.set_cookie('uid', uid, max_age=60*60*24*365*2, httponly=True, samesite='Lax')
        return resp
    return render_template('index.html')

@app.route('/validate_key', methods=['POST'])
def validate_key():
    """API密钥验证路由"""
    try:
        data = request.get_json()
        api_key = data.get('api_key', '').strip()
        
        if not api_key:
            return jsonify({
                'success': False,
                'message': '请输入API密钥'
            })
        
        # 验证密钥
        is_valid = validate_deepseek_api_key(api_key)
        
        return jsonify({
            'success': is_valid,
            'message': 'API密钥验证成功！' if is_valid else 'API密钥验证失败，请检查密钥是否正确'
        })
        
    except Exception as e:
        app.logger.error(f"密钥验证过程出错: {str(e)}")
        return jsonify({
            'success': False,
            'message': '验证过程出现错误，请稍后重试'
        }), 500

@app.route('/generate_inspiration', methods=['POST'])
def generate_inspiration():
    """生成创作灵感内容"""
    try:
        data = request.get_json()
        inspiration_type = data.get('inspiration_type', '').strip()
        api_key = data.get('api_key', '').strip()
        
        if not inspiration_type or not api_key:
            return jsonify({
                'success': False,
                'message': '缺少必要参数'
            })
        
        # 验证API密钥
        if not validate_deepseek_api_key(api_key):
            return jsonify({
                'success': False,
                'message': 'API密钥无效'
            })
        
        # 初始化AI处理器
        ai_processor = AIContentProcessor(api_key)
        
        # 生成灵感内容
        app.logger.info(f"开始生成{inspiration_type}创作灵感")
        inspiration_result = ai_processor.generate_inspiration(inspiration_type)
        
        if inspiration_result['success']:
            return jsonify({
                'success': True,
                'main_title': inspiration_result['main_title'],
                'subtitle': inspiration_result['subtitle'],
                'body_text': inspiration_result['body_text']
            })
        else:
            return jsonify({
                'success': False,
                'message': f'生成失败: {inspiration_result["error"]}'
            })
            
    except Exception as e:
        app.logger.error(f"生成创作灵感错误: {str(e)}")
        return jsonify({
            'success': False,
            'message': '服务器错误，请稍后重试'
        })

@app.route('/generate', methods=['POST'])
def generate():
    """图片生成路由"""
    try:
        # 验证必填字段
        required_fields = ['main_title', 'body_text', 'api_key']
        for field in required_fields:
            if not request.form.get(field, '').strip():
                return jsonify({
                    'success': False,
                    'message': f'请填写{field}'
                })
        
        # 获取表单数据
        main_title = request.form.get('main_title').strip()
        subtitle = request.form.get('subtitle', '').strip()
        body_text = request.form.get('body_text').strip()
        api_key = request.form.get('api_key').strip()
        
        # 处理上传的banner图片
        banner_file = request.files.get('banner_image')
        banner_filename = None
        
        if banner_file and banner_file.filename != '':
            if allowed_file(banner_file.filename):
                # 生成安全的文件名
                filename = secure_filename(banner_file.filename)
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                banner_filename = f"banner_{timestamp}_{filename}"
                banner_path = app.config['UPLOAD_FOLDER'] / banner_filename
                banner_file.save(banner_path)
            else:
                return jsonify({
                    'success': False,
                    'message': '不支持的图片格式，请上传PNG、JPG、JPEG、GIF或WebP格式的图片'
                })
        
        # 处理头像数据，采用基于用户 uid 的同名覆盖策略
        avatar_data = request.form.get('avatar_data')
        avatar_path = None
        
        app.logger.info(f"收到头像数据: {'是' if avatar_data else '否'}")
        if avatar_data:
            app.logger.info(f"头像数据长度: {len(avatar_data)}")
            app.logger.info(f"头像数据前100字符: {avatar_data[:100]}")
        
        # 取用户 uid，没有则生成一次性 uid 仅用于此次命名
        user_uid = request.cookies.get('uid') or uuid.uuid4().hex

        avatars_dir = app.config['UPLOAD_FOLDER'] / 'avatars'
        try:
            avatars_dir.mkdir(parents=True, exist_ok=True)
        except Exception:
            pass

        # 1 有前端上传的头像数据 则解码并覆盖写入 {uid}.png
        if avatar_data:
            try:
                import base64
                if avatar_data.startswith('data:image'):
                    header, data = avatar_data.split(',', 1)
                    image_data = base64.b64decode(data)

                    avatar_path = avatars_dir / f"{user_uid}.png"
                    with open(avatar_path, 'wb') as f:
                        f.write(image_data)
                    app.logger.info(f"头像已覆盖保存: {avatar_path}")
                else:
                    app.logger.warning("无效的头像数据格式")
                    avatar_path = None
            except Exception as e:
                app.logger.error(f"头像保存失败: {str(e)}")
                avatar_path = None
        else:
            # 2 未上传则尝试复用历史头像 {uid}.png 若存在 否则继续使用默认头像
            history_avatar = avatars_dir / f"{user_uid}.png"
            if history_avatar.exists():
                avatar_path = history_avatar
                app.logger.info(f"使用历史头像: {avatar_path}")
            else:
                app.logger.info("没有收到头像数据，也未找到历史头像，将使用默认头像")
        
        # AI内容处理（兼容前端已分段/加样式的文本）
        try:
            # 初始化AI处理器
            ai_processor = AIContentProcessor(api_key)
            
            # 处理内容
            app.logger.info(f"开始AI内容处理: {main_title}")
            # 如果前端传过来的 body_text 已经做了段落与样式处理
            # 约定通过 hidden 字段 `already_segmented` 或自动检测来决定
            already_segmented_flag = request.form.get('already_segmented', '').strip() == '1'
            if not already_segmented_flag:
                # 简单自动检测：若包含两个以上的双换行或包含我们定义的 strong 类名，则视为已处理
                import re
                if len(re.findall(r"\n\n", body_text)) >= 2 or re.search(r"<strong\s+class=\"(title|highlight)\"", body_text):
                    already_segmented_flag = True

            content_result = ai_processor.process_content(
                main_title, 
                subtitle, 
                ai_processor.normalize_frontend_text(body_text) if already_segmented_flag else body_text,
                templates_folder=str(app.config['TEMPLATES_FOLDER']),
                output_folder=str(app.config['OUTPUT_FOLDER']),
                already_segmented=already_segmented_flag
            )
            
            if not content_result['success']:
                return jsonify({
                    'success': False,
                    'message': f'AI内容处理失败: {content_result["error"]}'
                })
            
            # 图片生成
            app.logger.info(f"开始生成图片，共{content_result['total_pages']}页")
            image_generator = ImageGenerator(
                str(app.config['OUTPUT_FOLDER']),
                str(app.config['TEMPLATES_FOLDER'])
            )
            
            # 生成图片
            banner_path = None
            if banner_filename:
                banner_path = str(app.config['UPLOAD_FOLDER'] / banner_filename)
            
            avatar_file_path = None
            if avatar_path:
                avatar_file_path = str(avatar_path)
                app.logger.info(f"传递头像路径给图片生成器: {avatar_file_path}")
            else:
                app.logger.info("没有头像路径，将使用默认头像")
            
            generated_images = image_generator.generate_images(content_result, banner_path, avatar_path=avatar_file_path)
            
            app.logger.info(f"图片生成完成，共生成{len(generated_images)}张图片")
            
            return jsonify({
                'success': True,
                'message': f'图片生成成功！共生成{len(generated_images)}张图片',
                'images': generated_images,
                'title': main_title,
                'total_pages': content_result['total_pages'],
                'summary': content_result['summary']
            })
            
        except Exception as ai_error:
            app.logger.error(f"AI处理或图片生成失败: {str(ai_error)}")
            return jsonify({
                'success': False,
                'message': f'处理过程出现错误: {str(ai_error)}'
            }), 500
        
    except Exception as e:
        app.logger.error(f"图片生成过程出错: {str(e)}")
        return jsonify({
            'success': False,
            'message': '生成过程出现错误，请稍后重试'
        }), 500

@app.route('/output/<filename>')
def output_file(filename):
    """输出文件访问路由"""
    return send_from_directory(app.config['OUTPUT_FOLDER'], filename)

@app.errorhandler(413)
def too_large(e):
    """文件过大错误处理"""
    return jsonify({
        'success': False,
        'message': '上传文件过大，请选择小于16MB的图片'
    }), 413

@app.errorhandler(404)
def not_found(e):
    """404错误处理"""
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_error(e):
    """500错误处理"""
    app.logger.error(f"内部服务器错误: {str(e)}")
    return jsonify({
        'success': False,
        'message': '服务器内部错误，请稍后重试'
    }), 500

if __name__ == '__main__':
    # 开发环境配置
    app.run(debug=True, host='127.0.0.1', port=5000)
