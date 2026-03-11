from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # 数据库配置
    DATABASE_URL: str = "postgresql://admin:password@localhost:5432/moneymaker"
    
    # Redis 配置（用于聊天功能）
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # 应用配置
    SECRET_KEY: str = "your-secret-key"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # CORS 配置
    BACKEND_CORS_ORIGINS: list[str] = ["*"]
    
    class Config:
        env_file = ".env"


settings = Settings()
