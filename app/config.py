from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path


ENV_FILE = Path(__file__).resolve().parent.parent / ".env"


class Settings(BaseSettings):
    pinecone_api_key: str
    index_name: str = "dense-index"
    namespace: str = "global-profiles"
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    log_level: str = "info"
    
    # API Authentication
    api_token: str | None = None

    # OpenAI settings (optional at import time)
    openai_api_key: str | None = None
    openai_model: str = "gpt-4o-mini"
    openai_temperature: float = 0.2
    openai_max_output_tokens: int = 600

    # pydantic-settings v2 style config with absolute path to .env
    model_config = SettingsConfigDict(env_file=str(ENV_FILE), env_file_encoding="utf-8")


settings = Settings()

