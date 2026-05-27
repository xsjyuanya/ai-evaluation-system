本系统旨在解决传统听评课中效率低、主观性强、录像资源闲置等痛点。教师只需上传课堂实录视频（或使用监控系统自动录制的视频），系统自动完成：

🎙️ 语音转写（带时间戳的课堂实录）

📊 量化分析（师生话语占比、语速曲线、提问类型分布）

🤖 AI 评课报告（基于 DeepSeek 大模型，含教学结构、目标达成、思维发展等五大模块）

📄 导出 Word/PDF（内含自动生成的数据图表）

系统采用 FastAPI + React + Go 拉流引擎 架构，所有服务 Docker 容器化，提供 Windows/Linux 一键部署脚本，非技术人员也可轻松部署。

✨ 核心功能
模块	功能	说明
AI 评课	视频分片上传	支持 >500MB 大文件，每片 5MB，断点续传
语音智能转写	阿里云 Paraformer，60秒切片，带时间戳，MD5缓存避免重复计费
教案/设计融合	支持 PDF/Word 教案上传，AI 自动融合分析
教材知识库	内置 SQLite 教材库，自动匹配课标原文
大模型评课	DeepSeek 生成结构化报告，锁随机性（temperature=0.0, seed=42）
报告导出	一键导出 Word/PDF，图表由 Matplotlib 生成，印刷级清晰度
资源管理	百路并发拉流	Go + FFmpeg，支持 100+ 路 RTSP 7×24h 录制
磁盘看门狗	20秒检测文件大小，假死自动重启
课表批量提取	Excel 课表解析，按班级/学科/教师筛选，精确裁剪录像，语义化命名
定时排班录制	最多3个独立时段，支持跨夜，自动启停
异步打包下载	后台 3 路并发合并视频，生成 ZIP，进度轮询
系统管理	多用户权限	超管、管理员、使用者三级角色，操作日志审计
桌面控制台	Tkinter 本地管理工具（配置、分组、启停）
Web 实时预览	HLS 直播预览，心跳保活
🏗️ 技术架构
层级	技术选型
前端	React 19 + TypeScript + Vite + TailwindCSS
后端	FastAPI (Python 3.11)
拉流引擎	Go 1.22 + FFmpeg
语音识别	阿里云 DashScope (paraformer-v1)
大语言模型	DeepSeek API (deepseek-chat)
容器化	Docker + docker-compose
数据库	SQLite (教材库) + JSON 文件配置
🚀 快速开始（推荐：Docker 一键部署）
前置条件
安装 Docker Desktop (Windows/Mac) 或 Docker Engine (Linux)

获取 API 密钥：

DeepSeek API Key：访问 DeepSeek 开放平台 注册并创建 API Key

阿里云 DashScope API Key：访问 阿里云百炼 开通语音识别服务，获取 API Key

部署步骤
Windows 用户
双击 deploy_windows.bat

等待脚本自动安装 Docker 并拉取镜像

浏览器访问 http://localhost:8000

Linux / macOS 用户
bash
chmod +x deploy_linux.sh
sudo ./deploy_linux.sh
手动 Docker Compose 部署
bash
docker compose up -d --build
首次登录
地址：http://localhost:8000（或服务器 IP:8000）

默认账号：admin

默认密码：123456

首次登录强制修改密码

🔑 API 密钥配置（重要）
系统不存储任何 API 密钥，遵循零信任安全原则。您需要在前端页面（浏览器中）配置密钥：

登录系统后，点击页面右上角的“设置”图标（或首次使用评课功能时会自动弹出）

分别填入：

DeepSeek API Key：格式 sk-xxxxxxxxxxxxxxxx

阿里云 DashScope API Key：格式 sk-xxxxxxxxxxxxxxxx

密钥仅保存在您的浏览器本地（通过请求头 x-deepseek-key 和 x-aliyun-key 传递），后端不落盘

⚠️ 请妥善保管您的 API Key，不要提交到公共代码仓库。

📦 手动部署（非 Docker）
如果您希望在不使用 Docker 的环境下运行，请参考以下步骤：

1. 安装系统依赖（Ubuntu/Debian）
bash
sudo apt update
sudo apt install -y python3 python3-pip python3-venv ffmpeg
2. 安装 Go 编译环境（如需拉流引擎）
bash
wget https://golang.google.cn/dl/go1.22.2.linux-amd64.tar.gz
sudo tar -C /usr/local -xzf go1.22.2.linux-amd64.tar.gz
echo 'export PATH=$PATH:/usr/local/go/bin' >> ~/.profile
source ~/.profile
3. 克隆代码并安装 Python 依赖
bash
git clone https://github.com/xsjyuanya/ai-evaluation-system.git
cd ai-evaluation-system
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
4. 初始化教材数据库
bash
python init_db.py
5. 启动后端服务
bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
6. 构建前端（可选，使用预置 dist）
bash
cd frontend_dist   # 已包含编译后的前端文件
# 若需重新编译，请进入前端源码目录执行 npm run build
7. 启动拉流引擎（Go）
bash
cd ../camera-streaming-platform   # 另一个仓库
go build go_engine.go
./go_engine
📖 使用说明
AI 评课流程
登录 Web 端，点击“AI 评课”

上传课堂实录视频（MP4 格式）

可选：上传教案/教学设计文档（PDF/Word）

填写课题、学段学科、教师姓名等信息

点击“开始分析”，等待 5-15 分钟（取决于视频长度）

查看生成的评课报告，支持导出 Word 和 PDF

监控拉流与管理
管理员在“远程设备与全局控制”页面添加摄像头（填写 IP、品牌、账号密码）

系统自动生成 RTSP 地址并进行连通性探测

点击“启动全量拉流”或配置“定时排班录制”

在“录像回放与检索”页面，按时间范围检索并预览/下载录像

上传 Excel 课表，系统自动匹配课程，批量裁剪并打包下载

📡 API 文档
启动服务后，访问 http://localhost:8000/docs 查看交互式 API 文档（Swagger UI）。

主要接口：

POST /api/v1/upload_chunk – 视频分片上传

POST /api/v1/merge_and_evaluate – 合并视频并调用 AI 评课

POST /api/export-word – 导出评课报告为 Word

GET /api/cameras – 获取摄像头列表

POST /api/web_batch_download – 批量提取录像

……

❓ 常见问题
1. 语音转写失败或识别结果为空？
确保视频有清晰的人声，且音频编码为 AAC 或 PCM

检查阿里云 API Key 是否有效，账户是否有余额

查看日志：docker compose logs -f 或 journalctl -u rtsp -f

2. 评课报告内容不稳定（每次不一样）？
本系统已通过 temperature=0.0 和 seed=42 锁定随机性，同一视频多次生成结果应完全一致

若不一致，请检查 DeepSeek API 是否返回了错误或重试

3. 如何更新代码？
bash
git pull
docker compose down
docker compose up -d --build
4. 拉流引擎无法连接摄像头？
确认摄像头 RTSP 地址是否正确（可先用 VLC 测试）

检查网络连通性：ping 摄像头IP

查看 Go 引擎日志：docker compose logs go-engine

🤝 贡献与开源
本项目完全开源，欢迎提交 Issue 和 Pull Request。

GitHub 仓库：

AI 评课系统

摄像头拉流平台

📄 许可证
MIT License

📧 联系方式
如有问题，请联系项目作者：邓清心（贵阳市新世界学校）
