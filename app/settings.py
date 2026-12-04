from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="RJ_REST_",
        env_file=".env",
        extra="ignore",
    )

    request_timeout: float = 30.0
    proxy_url: str | None = None

    api_key: str | None = None
    rate_limit_per_minute: int = 60

    host: str = "127.0.0.1"
    port: int = 8000


@lru_cache
def get_settings() -> Settings:
    return Settings()