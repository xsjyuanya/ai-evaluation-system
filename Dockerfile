# 基础镜像：锁定 bullseye 版本，确保国内源加速脚本完美生效
FROM python:3.10-slim-bullseye

# 设置工作目录
WORKDIR /app

# 替换 apt 源为阿里云，并安装底层视频处理依赖与【开源中文字体】
RUN sed -i 's/deb.debian.org/mirrors.aliyun.com/g' /etc/apt/sources.list && \
    sed -i 's/security.debian.org/mirrors.aliyun.com/g' /etc/apt/sources.list && \
    apt-get update && \
    apt-get install -y --no-install-recommends \
    ffmpeg \
    libgl1 \
    libglib2.0-0 \
    fonts-wqy-microhei \
    fonts-wqy-zenhei \
    && rm -rf /var/lib/apt/lists/*

# 复制依赖清单并安装 Python 库
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 将当前目录下的所有代码复制进容器
COPY . .

# 清除 matplotlib 字体缓存，确保新装的中文字体生效
RUN rm -rf ~/.cache/matplotlib

# 暴露 8000 端口给宿主机
EXPOSE 8000

# 启动命令：运行 FastAPI 服务
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]