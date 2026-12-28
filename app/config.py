from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import SecretStr

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "MaintAI"
    environment: str = "local"
    log_level: str = "INFO"
    http_timeout_seconds: float = 10.0
    
    openai_api_key: SecretStr
    llm_model: str = "gpt-6-luna"
    llm_max_output_tokens: int = 400
    llm_timeout_seconds: float = 30.0


@lru_cache
def get_settings() -> Settings:
    return Settings()
