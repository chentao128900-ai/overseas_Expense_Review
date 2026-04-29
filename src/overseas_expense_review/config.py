from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    openai_api_key: str = ""
    openai_base_url: str = ""
    openai_model: str = "Qwen3-235B"

    ocr_api_url: str = "http://10.108.17.249:8080/layout-parsing"
    ocr_timeout_seconds: int = 120
    file_base_url: str = "http://10.108.13.165"


@lru_cache
def get_settings() -> Settings:
    return Settings()
