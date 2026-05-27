本系统旨在解决传统听评课中效率低、主观性强、录像资源闲置等痛点。教师只需上传课堂实录视频（或使用监控系统自动录制的视频），系统自动完成：

🎙️ 语音转写（带时间戳的课堂实录）

📊 量化分析（师生话语占比、语速曲线、提问类型分布）

🤖 AI 评课报告（基于 DeepSeek 大模型，含教学结构、目标达成、思维发展等五大模块）

📄 导出 Word/PDF（内含自动生成的数据图表）

获取 API 密钥：

DeepSeek API Key：访问 DeepSeek 开放平台 注册并创建 API Key

阿里云 DashScope API Key：访问 阿里云百炼 开通语音识别服务，获取 API Key

部署步骤

请详细的查看部署文档，部署非常简单；因为国内Docker的源地址不是很稳定，说明文档里面的源已经经过测试，可以连通并自动安装；如有嫌麻烦的，也可以直接加我，我提供离线部署的安装文档；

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

点击“开始分析”，等待 2-5 分钟（取决于视频长度）

查看生成的评课报告，支持导出 Word 和 PDF

❓ 常见问题
1. 语音转写失败或识别结果为空？
确保视频有清晰的人声，且音频编码为 AAC 或 PCM

检查阿里云 API Key 是否有效，账户是否有余额

查看日志：docker compose logs -f 或 journalctl -u rtsp -f

2. 评课报告内容不稳定（每次不一样）？
本系统已通过 temperature=0.0 和 seed=42 锁定随机性，同一视频多次生成结果应完全一致
若不一致，请检查 DeepSeek API 是否返回了错误或重试

📧 联系方式
如有问题，请联系项目作者：袁亚 13765005307（贵阳市新世界学校）
