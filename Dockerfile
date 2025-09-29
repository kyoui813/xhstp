FROM python:3.8-slim

# 环境准备
ENV PIP_NO_CACHE_DIR=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_INDEX_URL=https://pypi.tuna.tsinghua.edu.cn/simple \
    PIP_TRUSTED_HOST=pypi.tuna.tsinghua.edu.cn

# 切换 Debian 源到国内镜像（兼容 Debian 12+ 无 sources.list 的情况），并安装系统依赖
RUN set -eux; \
    if [ ! -f /etc/apt/sources.list ]; then \
      . /etc/os-release; \
      echo "deb http://mirrors.tuna.tsinghua.edu.cn/debian ${VERSION_CODENAME} main contrib non-free non-free-firmware" > /etc/apt/sources.list; \
      echo "deb http://mirrors.tuna.tsinghua.edu.cn/debian ${VERSION_CODENAME}-updates main contrib non-free non-free-firmware" >> /etc/apt/sources.list; \
      echo "deb http://mirrors.tuna.tsinghua.edu.cn/debian-security ${VERSION_CODENAME}-security main contrib non-free non-free-firmware" >> /etc/apt/sources.list; \
    else \
      sed -i 's@deb.debian.org@mirrors.tuna.tsinghua.edu.cn@g' /etc/apt/sources.list || true; \
      sed -i 's@security.debian.org@mirrors.tuna.tsinghua.edu.cn@g' /etc/apt/sources.list || true; \
    fi; \
    apt-get update; \
    apt-get install -y --no-install-recommends \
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

# 安装项目依赖 约束到 Flask 2.0.x 等（已启用国内 PyPI 源）
RUN pip install --no-cache-dir -r requirements.txt

# 配置 npm 源到国内镜像，并安装 Playwright 及浏览器核心
RUN npm config set registry https://registry.npmmirror.com \
    && pip install --no-cache-dir playwright==1.45.0 \
    && PLAYWRIGHT_DOWNLOAD_HOST=https://npmmirror.com/mirrors/playwright \
       python -m playwright install --with-deps chromium

# 说明：不再全局安装 npm 版 playwright，避免与 Python 版 playwright 的同名可执行文件冲突。
# 运行时使用 npx playwright ... 即可（npx 会按需拉取缓存）。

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


