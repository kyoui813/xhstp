# 部署指南 CentOS 7.9 使用 Docker 部署

本指南按 rules.md 与 gemini.md 的环境限制 编写在 CentOS 7.9 上使用 Docker 20.10.x 进行部署的步骤 避免使用更高版本依赖

## 前置条件
- CentOS 7.9 64 位
- Docker 20.10.x 已安装并运行 若未安装 建议使用宝塔面板或官方脚本安装 需确保使用稳定版

## 拉取代码
将项目代码上传至服务器 目录示例为 /opt/xhstp

## 构建镜像
进入项目目录 执行
```bash
docker build -t xhs-generator:stable .
```

说明
- Dockerfile 基于 python:3.8-slim 安装 Playwright 及 Chromium 与中文字体
- 镜像内使用 gunicorn 监听 8000 端口

## 运行容器
```bash
docker run -d \
  --name xhs-generator \
  -p 8000:8000 \
  -v /opt/xhstp/output:/app/output \
  -v /opt/xhstp/uploads:/app/uploads \
  --restart unless-stopped \
  xhs-generator:stable
```

访问 http://服务器IP:8000

## 生产运维建议
- 反向代理 推荐 Nginx stable 1.20.x 在 80 或 443 端口反代至 127.0.0.1:8000
- 限制文件大小 Nginx 中设置 client_max_body_size 20m 与后端 16MB 限制一致
- 日志与数据持久化 output 与 uploads 已通过挂载持久化 建议定期清理
- 资源限制 可通过 --cpus 与 --memory 设置容器配额

## 防火墙
开放 8000 或配置反向代理端口

## 故障排查
- 容器日志
```bash
docker logs -f xhs-generator
```
- 权限问题 确保 /opt/xhstp/output 与 /opt/xhstp/uploads 目录存在并对 Docker 用户可写
- Playwright 失败 镜像已安装 Chromium 与依赖 若网络受限可在内网环境放行必要域名或使用本地资源

## 安全与合规
- 不依赖 libssl 1.1.1+ 镜像内依赖保持在兼容范围
- 不使用需要 systemd 230+ 的特性
- 优先使用稳定版软件 不启用 mainline 依赖


