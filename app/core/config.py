from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    APP_NAME: str
    API_V1_PREFIX: str
    DEBUG: bool = True
    API_KEY: str
    DATABASE_URL: str


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore


settings = get_settings()
