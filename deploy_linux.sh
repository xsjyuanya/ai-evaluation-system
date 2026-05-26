#!/bin/bash
# AI 新世界智能教研评课系统 - Linux (Ubuntu/Debian) 一键部署脚本

echo "=================================================="
echo "  启动 AI 新世界教研系统 Linux 一键部署流水线"
echo "=================================================="

# 1. 检查是否安装了 Docker
if ! command -v docker &> /dev/null; then
    echo "[1/3] 未检测到 Docker，正在自动为您安装..."
    # 使用官方一键安装脚本
    curl -fsSL https://get.docker.com -o get-docker.sh
    sudo sh get-docker.sh
    # 将当前用户加入 docker 组以避免 sudo 权限问题
    sudo usermod -aG docker $USER
    echo "Docker 安装完成！"
    rm get-docker.sh
else
    echo "[1/3] Docker 环境已就绪。"
fi

# 2. 检查 docker compose 插件
if ! docker compose version &> /dev/null; then
    echo "警告: 未检测到 Docker Compose 插件，请手动安装！"
    exit 1
fi

echo "[2/3] 正在构建并启动 AI 教研系统容器..."
# 赋予关键目录权限防止容器内无权限写入
mkdir -p temp_uploads transcripts_cache
chmod -R 777 temp_uploads transcripts_cache

# 3. 后台启动服务
sudo docker compose up -d --build

echo "=================================================="
echo "部署成功！系统正在后台运行。"
echo "访问地址: http://服务器IP:8000"
echo "查看运行日志: sudo docker compose logs -f"
echo "=================================================="