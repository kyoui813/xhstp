FROM python:3.8-slim

# 环境准备
ENV PIP_NO_CACHE_DIR=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# 安装系统依赖：用于 Pillow、Playwright 及中文字体
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl ca-certificates fonts-noto-cjk unzip gnupg \
    libglib2.0-0 libnss3 libgdk-pixbuf2.0-0 libgtk-3-0 libx11-6 libx11-xcb1 \
    libxcomposite1 libxdamage1 libxext6 libxfixes3 libxrandr2 libxshmfence1 \
    libasound2 libatk1.0-0 libatk-bridge2.0-0 libpangocairo-1.0-0 \
    libpango-1.0-0 libcairo2 libxkbcommon0 xdg-utils \
    nodejs npm \
    && rm -rf /var/lib/apt/lists/*

# 复制项目文件
WORKDIR /app
COPY requirements.txt ./

# 安装项目依赖 约束到 Flask 2.0.x 等
RUN pip install --no-cache-dir -r requirements.txt

# 安装 Playwright 及浏览器核心
RUN pip install --no-cache-dir playwright==1.45.0 && \
    python -m playwright install --with-deps chromium

# 验证 npx 可用 并预装 playwright CLI
RUN npm i -g playwright@1.45.0

# 复制全部源码
COPY . .

# 运行时环境变量
ENV FLASK_ENV=production \
    LINES_PER_PAGE=22 \
    CHARS_PER_LINE=28

# 创建运行所需目录
RUN mkdir -p /app/uploads/avatars /app/output

# 暴露端口
EXPOSE 8000

# 使用 gunicorn 启动
CMD ["gunicorn", "-w", "2", "-k", "gthread", "-b", "0.0.0.0:8000", "app:app"]


