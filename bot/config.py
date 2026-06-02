from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List

class Settings(BaseSettings):
    BOT_TOKEN: str
    ADMIN_IDS: str  # Comma-separated string of IDs
    OPENROUTER_API_KEY: str
    DB_URL: str = "sqlite+aiosqlite:///data.db"

    # Model configuration
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    @property
    def admin_ids_list(self) -> List[int]:
        ids = []
        for v in self.ADMIN_IDS.split(','):
            v = v.strip()
            if v and v.lstrip('-').isdigit():
                ids.append(int(v))
        return ids

config = Settings()
