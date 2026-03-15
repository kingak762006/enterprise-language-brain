from pydantic_settings import BaseSettings
from typing import List, Optional


class Settings(BaseSettings):
    APP_NAME: str = "Enterprise Language Brain"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True

    SECRET_KEY: str = "elb-dev-secret-key"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440

    # SQLite — zero install required
    DATABASE_URL: str = "sqlite+aiosqlite:///./elb.db"

    ALLOWED_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:5173", "http://127.0.0.1:5173"]

    # LLM — groq is free & fastest, get key at groq.com
    LLM_PROVIDER: str = "groq"           # groq | openai | ollama | none
    GROQ_API_KEY: Optional[str] = None
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "llama3.2:3b"
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_BASE_URL: str = "https://api.openai.com/v1"
    OPENAI_MODEL: str = "gpt-4o-mini"

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
