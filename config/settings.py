"""
config/settings.py
───────────────────
Jarvis configuration — loaded from .env file.
"""

from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # AI
    AI_PROVIDER: str = "anthropic"  # anthropic | openai | gemini
    ANTHROPIC_API_KEY: str = ""
    ANTHROPIC_MODEL: str = "claude-4-5-sonnet"
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o-mini"
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-flash-latest"

    # Jarvis identity
    JARVIS_NAME: str = "ALI'S JARVIS"
    JARVIS_LANGUAGE: str = "uz"
    JARVIS_VOICE_ENABLED: bool = True
    JARVIS_WAKE_WORD: str = "jarvis"

    # STT
    STT_ENGINE: str = "google"   # google | whisper | sphinx

    # TTS
    TTS_RATE: int = 175
    TTS_VOLUME: float = 0.9

    # Logging
    LOG_LEVEL: str = "INFO"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
