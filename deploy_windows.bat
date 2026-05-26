@echo off
chcp 65001 >nul
title AI 教研系统 - Windows 一键部署

echo ==================================================
echo   启动 AI 教研系统 Windows 容器化部署流水线
echo ==================================================

rem 1. 检查是否安装了 Docker
docker --version >nul 2>&1
if %errorlevel% neq 0 goto :no_docker

echo [1/4] Docker 环境已就绪。

rem 2. 创建持久化数据目录
if not exist "temp_uploads" mkdir "temp_uploads"
if not exist "transcripts_cache" mkdir "transcripts_cache"

echo [2/4] 正在自动检测并对齐核心代码变量...
if exist "llm_service.py" (
powershell -Command "(Get-Content 'llm_service.py' -Encoding UTF8) -replace '\bSYSTEM_PROMPT\b', 'EVALUATION_PROMPT' | Set-Content 'llm_service.py' -Encoding UTF8"
)
if exist "app\llm_service.py" (
powershell -Command "(Get-Content 'app\llm_service.py' -Encoding UTF8) -replace '\bSYSTEM_PROMPT\b', 'EVALUATION_PROMPT' | Set-Content 'app\llm_service.py' -Encoding UTF8"
)

echo [3/4] 正在深度清理旧缓存并强制打包最新代码(约需1分钟，请耐心等待)...
docker compose build --no-cache
if %errorlevel% neq 0 goto :build_failed

echo [4/4] 正在启动全新容器...
docker compose up -d
if %errorlevel% neq 0 goto :deploy_failed

:success
echo.
echo ==================================================
echo [成功] 部署成功!系统已在后台稳定运行。
echo.
echo 请在浏览器中访问: http://localhost:8000
echo.
echo 如果需要停止系统,请使用命令: docker compose down
echo ==================================================
pause
exit /b

:no_docker
echo [错误] 未检测到 Docker Desktop!
echo 请先前往 Docker 官网下载并安装 Docker Desktop。
echo 安装并启动后,再次双击运行本脚本。
pause
exit /b

:build_failed
echo.
echo ==================================================
echo [网络拉取失败] 无法拉取 Docker 镜像！
echo.
echo 通常是因为没有配置国内镜像源，或者网络波动。
echo.
echo *** 请打开本文件夹中的《本地部署指南.txt》 ***
echo *** 并在最下方【常见问题】中找到修复方法！ ***
echo.
echo 按照说明配置好 Docker 齿轮里的参数并重启后，
echo 重新双击运行本脚本即可解决。
echo ==================================================
pause
exit /b

:deploy_failed
echo.
echo ==================================================
echo [致命错误] Docker 启动失败!
echo 请点击 Docker Desktop 里的容器名称查看具体日志。
echo ==================================================
pause
exit /b