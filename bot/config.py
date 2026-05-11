from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import cached_property
from typing import List

class Settings(BaseSettings):
    BOT_TOKEN: str
    ADMIN_ID: str  # Can be a single ID or comma-separated list of IDs
    OPENROUTER_API_KEY: str
    DB_URL: str = "sqlite+aiosqlite:///data.db"

    # Model configuration
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    @cached_property
    def admin_ids_list(self) -> List[int]:
        """Returns a list of admin integer IDs."""
        try:
            return [int(id_str.strip()) for id_str in self.ADMIN_ID.split(",") if id_str.strip()]
        except ValueError:
            return []

config = Settings()
