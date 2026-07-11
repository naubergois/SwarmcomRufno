from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    deepseek_api_key: str
    deepseek_base_url: str = "https://api.deepseek.com"
    deepseek_model: str = "deepseek-chat"
    book_language: str = "pt-BR"
    output_dir: str = "/output"
    knowledge_dir: str = "/knowledge"
    ruflo_host: str = "ruflo"
    ruflo_mcp_port: int = 3920
    max_tokens: int = 4096
    temperature: float = 0.55


@lru_cache
def get_settings() -> Settings:
    return Settings()
