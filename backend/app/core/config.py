"""Application configuration via Pydantic Settings."""

from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # App
    APP_NAME: str = "SmartPhoto"
    APP_DEBUG: bool = False
    APP_HOST: str = "0.0.0.0"
    APP_PORT: int = 8000

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://smartphoto:smartphoto_dev_2026@localhost:5432/smartphoto"

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # MinIO
    MINIO_ENDPOINT: str = "localhost:9000"
    MINIO_ACCESS_KEY: str = "minioadmin"
    MINIO_SECRET_KEY: str = "minioadmin_dev_2026"
    MINIO_BUCKET: str = "smartphoto"
    MINIO_SECURE: bool = False

    # JWT
    JWT_SECRET_KEY: str = "change-me-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 1440

    # AI - LLM
    LLM_API_URL: str = "https://token-plan-cn.xiaomimimo.com/v1"
    LLM_API_KEY: str = ""
    LLM_MODEL: str = "mimo-v2.5-pro"

    # AI - Replicate
    REPLICATE_API_TOKEN: str = ""

    # Upload
    UPLOAD_MAX_SIZE_MB: int = 20
    IMAGE_EXPIRE_HOURS: int = 24

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


@lru_cache()
def get_settings() -> Settings:
    return Settings()
