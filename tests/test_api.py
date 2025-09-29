import json
import base64
import types

import pytest


@pytest.fixture()
def client(monkeypatch):
    # 导入 Flask 应用
    from app import app as flask_app

    # 默认打桩：密钥验证为真
    from app import validate_deepseek_api_key
    monkeypatch.setattr('app.validate_deepseek_api_key', lambda api_key: True)

    # 打桩 AIContentProcessor.process_content 为稳定返回
    class DummyAI:
        def __init__(self, api_key):
            self.api_key = api_key

        def normalize_frontend_text(self, t):
            return t

        def process_content(self, main_title, subtitle, body_text, templates_folder=None, output_folder=None, already_segmented=False):
            return {
                'success': True,
                'main_title': main_title,
                'subtitle': subtitle,
                'summary': '摘要',
                'pages': ['&emsp;&emsp;第一页'],
                'total_pages': 1,
            }

    monkeypatch.setattr('app.AIContentProcessor', DummyAI)

    # 打桩 ImageGenerator.generate_images 返回固定列表
    class DummyGen:
        def __init__(self, output_folder, templates_folder):
            self.output_folder = output_folder
            self.templates_folder = templates_folder

        def generate_images(self, content_result, banner_path, avatar_path=None):
            return [
                {
                    'url': '/output/demo_page_cover.png',
                    'filename': 'demo_page_cover.png'
                },
                {
                    'url': '/output/demo_page_1.png',
                    'filename': 'demo_page_1.png'
                },
            ]

        def auto_cleanup_old_images(self, days):
            return

    monkeypatch.setattr('app.ImageGenerator', DummyGen)

    flask_app.config['TESTING'] = True
    return flask_app.test_client()


def test_validate_key_missing(client):
    resp = client.post('/validate_key', data=json.dumps({}), content_type='application/json')
    data = json.loads(resp.data.decode('utf-8'))
    assert data['success'] is False
    assert '请输入API密钥' in data['message']


def test_validate_key_success(client, monkeypatch):
    monkeypatch.setattr('app.validate_deepseek_api_key', lambda k: True)
    resp = client.post('/validate_key', data=json.dumps({'api_key': 'abc'}), content_type='application/json')
    data = json.loads(resp.data.decode('utf-8'))
    assert data['success'] is True


def test_validate_key_fail(client, monkeypatch):
    monkeypatch.setattr('app.validate_deepseek_api_key', lambda k: False)
    resp = client.post('/validate_key', data=json.dumps({'api_key': 'bad'}), content_type='application/json')
    data = json.loads(resp.data.decode('utf-8'))
    assert data['success'] is False


def test_generate_missing_fields(client):
    # 缺少 main_title
    form = {
        'body_text': '内容',
        'api_key': 'k'
    }
    resp = client.post('/generate', data=form)
    data = json.loads(resp.data.decode('utf-8'))
    assert data['success'] is False
    assert '请填写' in data['message']


def test_generate_success_basic(client):
    # 构造最小表单
    form = {
        'main_title': '标题',
        'subtitle': '副',
        'body_text': '正文一\n\n正文二',
        'api_key': 'k'
    }
    resp = client.post('/generate', data=form)
    data = json.loads(resp.data.decode('utf-8'))
    assert data['success'] is True
    assert isinstance(data['images'], list)
    assert data['total_pages'] == 1


def test_generate_ai_fail(client, monkeypatch):
    # 让 AI 返回失败
    class FailAI:
        def __init__(self, api_key):
            pass

        def normalize_frontend_text(self, t):
            return t

        def process_content(self, *args, **kwargs):
            return {'success': False, 'error': 'boom'}

    monkeypatch.setattr('app.AIContentProcessor', FailAI)

    form = {
        'main_title': '标题',
        'subtitle': '',
        'body_text': '正文',
        'api_key': 'k'
    }
    resp = client.post('/generate', data=form)
    data = json.loads(resp.data.decode('utf-8'))
    assert data['success'] is False
    assert 'AI内容处理失败' in data['message']


