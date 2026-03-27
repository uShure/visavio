import os
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class Settings(BaseSettings):
    bot_token: str = Field(..., validation_alias="BOT_TOKEN")
    admin_id: int = Field(..., validation_alias="ADMIN_ID")
    db_url: str = Field("sqlite+aiosqlite:///bot.db", validation_alias="DB_URL")
    openrouter_api_key: str = Field(..., validation_alias="OPENROUTER_API_KEY")
    openrouter_model: str = Field("openai/gpt-3.5-turbo", validation_alias="OPENROUTER_MODEL")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

config = Settings()
