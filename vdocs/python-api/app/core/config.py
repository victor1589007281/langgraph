"""应用配置"""

from typing import List
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """应用配置"""
    
    # API 配置
    API_TITLE: str = "LangGraph RESTful API"
    API_VERSION: str = "1.0.0"
    API_DESCRIPTION: str = "LangGraph 能力的 RESTful API 封装"
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    
    # 数据库配置
    DATABASE_URL: str = "postgresql://langgraph:langgraph123@localhost:5432/langgraph"
    SQLITE_DB_PATH: str = "./data/checkpoints.db"
    
    # LLM API Keys
    ANTHROPIC_API_KEY: str = ""
    OPENAI_API_KEY: str = ""
    
    # Redis 配置
    REDIS_URL: str = "redis://localhost:6379"
    
    # 日志配置
    LOG_LEVEL: str = "INFO"
    
    # 安全配置
    API_KEY: str = ""
    CORS_ORIGINS: List[str] = ["*"]
    
    # 性能配置
    MAX_WORKERS: int = 4
    TIMEOUT: int = 300
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()

