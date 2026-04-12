"""
config.py — Environment Configuration
Load secrets from .env file (never hard-code credentials!)
"""

from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # ── Database ──
    DB_HOST: str = "localhost"
    DB_PORT: int = 3306
    DB_USER: str = "root"
    DB_PASSWORD: str = "your_password_here"
    DB_NAME: str = "nutriheal_db"

    # ── JWT ──
    JWT_SECRET_KEY: str = "nutriheal-super-secret-change-in-production-2024"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 1440   # 24 hours

    # ── File Upload ──
    UPLOAD_DIR: str = "uploads"
    MAX_FILE_SIZE_MB: int = 10

    # ── External APIs (optional) ──
    OPENAI_API_KEY: str = ""
    NUTRITIONIX_API_KEY: str = ""

    class Config:
        env_file = ".env"          # reads from .env file
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
