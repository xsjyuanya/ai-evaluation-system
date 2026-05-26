import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # ==========================================
    # 1. 大模型 API 配置 (DeepSeek)
    # ==========================================
    # 🚨 安全脱敏：不再硬编码，密钥保存在使用者的浏览器本地！
    LLM_API_KEY: str = ""
    LLM_BASE_URL: str = "https://api.deepseek.com"
    LLM_MODEL_NAME: str = "deepseek-chat"

    # ==========================================
    # 2. 语音识别 API 配置 (阿里云百炼 DashScope)
    # ==========================================
    # 🚨 安全脱敏：不再硬编码，密钥保存在使用者的浏览器本地！
    ALIYUN_API_KEY: str = ""
    ALIYUN_ASR_MODEL: str = "paraformer-v1"

    # ==========================================
    # 3. 基础参数控制
    # ==========================================
    MAX_RETRIES: int = 3
    TIMEOUT_SECONDS: int = 180

settings = Settings()