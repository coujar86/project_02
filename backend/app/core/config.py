import os
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field
from pathlib import Path
from datetime import timedelta
from functools import lru_cache
from urllib.parse import quote_plus
from typing import Literal

_CURRENT_FILE = Path(__file__).resolve()
_APP_DIR = _CURRENT_FILE.parent.parent
_ROOT_DIR = _APP_DIR.parent

_env = os.getenv("ENV_FILE")
_ENV_FILE = Path(_env) if _env else (_ROOT_DIR / ".env.local")
if not _ENV_FILE.exists():
    raise RuntimeError(f"Env file not found: {_ENV_FILE}")


class Settings(BaseSettings):
    app_env: str = Field("local", alias="APP_ENV")
    log_level: str = Field("DEBUG", alias="LOG_LEVEL")

    db_user: str = Field(..., alias="DB_USER")
    db_password: str = Field(..., alias="DB_PASSWORD")
    db_host: str = Field("localhost", alias="DB_HOST")
    db_port: int = Field(3306, alias="DB_PORT")
    db_name: str = Field(..., alias="DB_NAME")

    redis_host: str = Field("localhost", alias="REDIS_HOST")
    redis_port: int = Field(6379, alias="REDIS_PORT")
    redis_db: int = Field(0, alias="REDIS_DB")

    secret_key: str = Field(..., alias="SECRET_KEY")
    jwt_algorithm: str = Field("HS256", alias="JWT_ALGORITHM")
    access_token_expire_seconds: int = Field(600, alias="ACCESS_TOKEN_EXPIRE")
    refresh_token_expire_seconds: int = Field(604800, alias="REFRESH_TOKEN_EXPIRE")

    topic_cache_expire_seconds: int = Field(86400, alias="TOPIC_CACHE_EXPIRE")
    mutable_cache_expire_seconds: int = Field(3600, alias="MUTABLE_CACHE_EXPIRE")

    v2_api_secret: str = Field(..., alias="V2_API_SECRET")
    cookie_domain: str | None = Field(None, alias="COOKIE_DOMAIN")
    cookie_samesite: Literal["lax", "strict", "none"] = Field(
        "lax", alias="COOKIE_SAMESITE"
    )
    cookie_secure_override: bool | None = Field(None, alias="COOKIE_SECURE")
    cors_allow_origins_raw: str = Field(
        "http://localhost:3000,http://127.0.0.1:3000",
        alias="CORS_ALLOW_ORIGINS",
    )
    membership_post_limits: dict[str, int] = Field(
        default_factory=lambda: {"bronze": 1, "silver": 3, "gold": 6, "vip": 15}
    )

    @property
    def cookie_secure(self) -> bool:
        if self.cookie_secure_override is not None:
            return self.cookie_secure_override
        return self.app_env.lower() in {"prod", "production", "staging"}

    @property
    def cors_allow_origins(self) -> list[str]:
        return [
            origin.strip()
            for origin in self.cors_allow_origins_raw.split(",")
            if origin.strip()
        ]

    @property
    def db_netloc(self) -> str:
        user = quote_plus(self.db_user)
        password = quote_plus(self.db_password)
        db = quote_plus(self.db_name)
        return f"{user}:{password}@{self.db_host}:{self.db_port}/{db}"

    @property
    def database_url(self) -> str:
        return f"mysql+asyncmy://{self.db_netloc}?charset=utf8mb4"

    @property
    def sync_database_url(self) -> str:
        return f"mysql+pymysql://{self.db_netloc}?charset=utf8mb4"

    @property
    def redis_url(self) -> str:
        return f"redis://{self.redis_host}:{self.redis_port}/{self.redis_db}"

    @property
    def access_token_expire(self) -> timedelta:
        return timedelta(seconds=self.access_token_expire_seconds)

    @property
    def refresh_token_expire(self) -> timedelta:
        return timedelta(seconds=self.refresh_token_expire_seconds)

    model_config = SettingsConfigDict(
        env_file=_ENV_FILE,
        env_file_encoding="utf-8",
        extra="allow",
        case_sensitive=True,
        populate_by_name=True,
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
