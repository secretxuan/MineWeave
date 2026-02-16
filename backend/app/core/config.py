from pydantic_settings import BaseSettings
from typing import Optional
from functools import lru_cache


class Settings(BaseSettings):
    # 应用配置
    APP_NAME: str = "MineWeave"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    SECRET_KEY: str = "mineweave-secret-key-change-in-production"

    # 数据库配置
    DATABASE_URL: str = "sqlite:///./mineweave.db"

    # Redis配置
    REDIS_URL: Optional[str] = None

    # 智谱AI配置
    ZHIPU_API_KEY: str = "b9397bddf43845779fe6595d39dc8f55.SbtLd1vfSvC6Gb8z"
    ZHIPU_MODEL: str = "glm-4"

    # 向量数据库配置
    CHROMA_PERSIST_DIR: str = "./data/chroma"

    # JWT配置
    JWT_SECRET_KEY: str = "jwt-secret-key-change-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_HOURS: int = 24

    # 文件上传配置
    MAX_UPLOAD_SIZE: int = 50 * 1024 * 1024  # 50MB
    UPLOAD_DIR: str = "./data/uploads"

    # 工作流配置
    MAX_WORKFLOW_NODES: int = 100
    WORKFLOW_TIMEOUT: int = 300  # 秒

    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
