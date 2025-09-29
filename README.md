# 小红书风格图文批量生成器

一个基于 Flask 的 Web 应用 将长文转为小红书风格多图内容 封面与内容页严格 3:4 比例 使用 DeepSeek 完成摘要 分段 样式与分页 使用 Playwright 截图生成 PNG

## 功能亮点
- 智能摘要与样式处理 强化主副标题与重点高亮
- 智能分页 按行数估算 保持段落完整 支持 LINES_PER_PAGE 与 CHARS_PER_LINE 环境变量覆盖
- 固定视口截图 首页 540×720 内容页 1080×1440 fullPage false
- 多页生成 支持 Banner 与头像上传 未上传自动使用默认头像
- 现代化 UI 蓝色科技风 配套进度面板 支持实时进度与取消

## 技术栈
- 后端 Flask 2.0.x Jinja2 Requests
- 前端 模板样式分离 web-style.css 与 template-style.css
- 截图 Playwright MCP 或 Playwright CLI
- AI DeepSeek API 参见 rules.md

## 本地快速开始
```bash
pip install -r requirements.txt
python app.py
# 浏览器打开 http://127.0.0.1:5000
```

## 使用 Docker
已提供 Dockerfile 基于 Python 3.8 并安装 Playwright 浏览器核心
```bash
docker build -t xhs-generator .
docker run --rm -p 8000:8000 -v %cd%/output:/app/output -v %cd%/uploads:/app/uploads xhs-generator
# 打开 http://127.0.0.1:8000
```

## 文档
- rules.md 视觉与逻辑唯一规范
- manual.md 本地运行配置与使用详解，包含
  - 页面逐块操作指南：API 配置、头像上传、内容配置、创作灵感、进度面板、结果区
  - 数据存储与轻量化：API Key 与头像主要保存在浏览器侧，后端不落库
  - 文本处理与排版：自动分段、段落规范、自动换行、按行数分页、高亮与加粗、封面摘要约 120 字
  - 全流程示意图与字段规则表：输入规则、长度建议与命名规范
- deployment.md 在 CentOS 7.9 使用 Docker 部署
- experience.md 项目经验总结

## 运行前提
- Python 3.8 建议 3.8.x。Windows 可至微软应用商店或 Python 官网安装；macOS 建议使用 pyenv；Linux 使用系统包管理器或 pyenv。
- 本地默认端口 5000；Docker 容器端口 8000，对外映射示例见上文。

## 环境变量
- LINES_PER_PAGE 控制每页估算行数，默认 22。
- CHARS_PER_LINE 控制每行估算字符数，默认 28。

可选 .env 示例
```bash
LINES_PER_PAGE=22
CHARS_PER_LINE=28
```

## 文件路径与挂载
- uploads 用户上传目录，包含 avatars 子目录，头像以 uid.png 命名，uid 来源于浏览器 Cookie。
- output 生成图片目录，文件命名为 主标题_时间戳_page_n.png，首页为 page_cover。
- Docker 运行时建议挂载
```bash
-v %cd%/uploads:/app/uploads -v %cd%/output:/app/output
```

## 数据安全与轻量化
- 不使用数据库，尽量把状态留在浏览器侧。
- API Key 与头像以浏览器存储为主；调用时按需随请求发送，后端不落库，仅当次使用。

## 快速演示步骤
1. 在页面填入 DeepSeek API Key，点击 验证。
2. 选择头像图片或跳过使用默认头像。
3. 填主标题与副标题，粘贴正文，或用创作灵感一键填充再微调。
4. 点击 开始生成，等待进度完成，在结果区单张下载或全部下载。

## 常见问题与更多细节
- 见 manual.md 的 FAQ、小节“页面结构与操作指引”“生成规则与版式要点”。

## 版本与兼容
- Flask 2.0.x，Jinja2，Requests。
- Playwright CLI 与 Chromium 在 Docker 镜像中已安装；本地运行可选安装 Node 与 npx playwright。
- 服务器限制参见 rules.md，推荐在 Docker 中运行以获得一致环境。

## 许可证与贡献
- 许可证 可按实际需要添加 LICENSE 文件。
- 欢迎提交 Issue 与 PR，建议遵循 Conventional Commits。
