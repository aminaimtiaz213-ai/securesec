"""Application configuration loaded from environment variables."""

from functools import lru_cache
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "CyberSec Management Platform"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True

    # Oracle: oracle+oracledb://user:pass@localhost:1521/?service_name=XEPDB1
    DATABASE_URL: str = "oracle+oracledb://cybersec:CyberSec123@localhost:1521/?service_name=XEPDB1"

    SECRET_KEY: str = "change-this-secret-key-in-production-use-openssl-rand"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # AES-256 master key (32 bytes base64) - generate per deployment
    ENCRYPTION_KEY: str = "dGhpcy1pcy0zMi1ieXRlLWtleS1mb3ItYWVzMjU2ISE="

    CORS_ORIGINS: str = "http://localhost:5173,http://localhost:3000"

    UPLOAD_DIR: str = "uploads"
    MAX_UPLOAD_MB: int = 25

    class Config:
        env_file = ".env"
        case_sensitive = True

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
