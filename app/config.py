"""
Agentic Data Discovery Bot - Configuration Module
Handles all application configuration and environment variables.
"""

import os
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # API Keys
    gemini_api_key: str = ""
    
    # Application Settings
    app_env: str = "development"
    app_debug: bool = True
    app_port: int = 8000
    app_name: str = "Agentic Data Discovery Bot"
    app_version: str = "1.0.0"
    
    # Security
    secret_key: str = "dev-secret-key-change-in-production"
    
    # Database
    database_url: str = "sqlite+aiosqlite:///./data/metadata.db"
    
    # LLM Settings
    gemini_model: str = "gemini-pro"
    max_tokens: int = 2048
    temperature: float = 0.3
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


settings = get_settings()
