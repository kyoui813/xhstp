# 小红书风格图文生成器

一个基于AI的小红书风格图文内容自动生成工具，支持智能分段、样式排版和批量图片生成。

## 🌟 项目特色

- **🎨 现代化UI设计**：蓝色科技风格，融入可爱动画元素
- **🤖 AI智能处理**：集成DeepSeek API，智能分段和内容优化
- **📱 响应式布局**：完美支持桌面和移动设备
- **✨ 产品级体验**：实时验证、拖拽上传、通知系统

## 🚀 快速开始

### 环境要求

- Python 3.8+ 
- pip 包管理器
- 现代浏览器（Chrome、Firefox、Safari、Edge）

### 1. 克隆项目

```bash
git clone <your-repository-url>
cd xhstp
```

### 2. 安装依赖

```bash
# 安装Python依赖包
pip install -r requirements.txt
```

### 3. 启动项目

```bash
# 启动Flask开发服务器
python app.py
```

项目启动后，你会看到类似以下输出：
```
 * Serving Flask app 'app' (lazy loading)
 * Environment: production
 * Debug mode: on
 * Running on http://127.0.0.1:5000
Press CTRL+C to quit
```

### 4. 访问应用

在浏览器中打开：**http://127.0.0.1:5000**

## 🔄 项目管理

### 启动项目
```bash
python app.py
```

### 重启项目
当你修改了代码文件时，Flask会自动检测变化并重启：
- 代码修改会触发自动重启
- 控制台会显示 "Detected change in..." 信息

如需手动重启：
1. 在控制台按 `Ctrl+C` 停止服务器
2. 重新运行 `python app.py`

### 停止项目
在控制台按 `Ctrl+C`

## 📁 项目结构

```
xhstp/
├── app.py                 # Flask主应用
├── config.py             # 配置文件
├── requirements.txt      # Python依赖
├── .gitignore           # Git忽略文件
├── templates/           # HTML模板
│   ├── index.html       # 主页面
│   ├── template_cover.html    # 首页模板
│   ├── template_content.html  # 内容页模板
│   └── 404.html         # 404错误页
├── static/              # 静态资源
│   ├── style.css        # 样式文件
│   └── script.js        # JavaScript文件
├── uploads/             # 用户上传文件（忽略）
├── output/              # 生成图片输出（忽略）
└── tests/               # 测试文件
    ├── test_visual_diff.py
    └── reference/       # 参考图片
```

## 🎯 使用指南

### 1. API密钥配置
- 获取DeepSeek API密钥
- 在界面中输入并验证密钥
- 支持显示/隐藏密钥功能

### 2. 创作内容
- **主标题**：输入吸引人的标题（10-20字）
- **副标题**：可选补充说明（最多30字）
- **正文内容**：输入要生成的文本内容
- **Banner图片**：可选上传背景图片

### 3. 快速开始
点击左侧"创作灵感"中的任意模板：
- 🎨 美妆心得
- 🍽️ 美食探店  
- ✈️ 旅行攻略
- 📚 学习笔记

### 4. 生成图片
填写完信息后点击"开始生成"，AI将：
- 智能分析和分段文本
- 自动添加重点标注
- 生成多张小红书风格图片

## 🛠️ 技术栈

- **后端**：Flask 2.0.3
- **前端**：HTML5 + CSS3 + JavaScript
- **AI处理**：DeepSeek API
- **图片处理**：Pillow
- **样式框架**：自定义CSS3动画

## ⚠️ 注意事项

1. **开发环境**：当前为开发服务器，生产环境请使用gunicorn
2. **文件上传**：支持PNG、JPG、JPEG、GIF、WebP格式，最大16MB
3. **API密钥**：需要有效的DeepSeek API密钥才能使用AI功能
4. **浏览器兼容性**：建议使用现代浏览器以获得最佳体验

## 🐛 故障排除

### 常见问题

**Q: 无法安装依赖包？**
```bash
# 尝试升级pip
pip install --upgrade pip
# 或使用国内镜像源
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple/
```

**Q: Flask服务器无法启动？**
- 检查Python版本是否为3.8+
- 确保所有依赖包已正确安装
- 检查5000端口是否被占用

**Q: 页面样式显示异常？**
- 清除浏览器缓存
- 检查static文件夹中的CSS和JS文件是否存在

**Q: API密钥验证失败？**
- 确认DeepSeek API密钥有效性
- 检查网络连接
- 确认API额度是否充足

## 📞 技术支持

如遇到问题，请检查：
1. 控制台错误信息
2. 浏览器开发者工具
3. Flask调试输出日志

---

🎉 享受创作小红书风格图文内容的乐趣吧！
