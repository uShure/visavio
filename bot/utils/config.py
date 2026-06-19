from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List

class Settings(BaseSettings):
    BOT_TOKEN: str
    ADMIN_ID: str
    OPENROUTER_API_KEY: str
    DB_URL: str

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @property
    def admin_ids_list(self) -> List[int]:
        """Parses ADMIN_ID environment variable into a list of integers."""
        if not self.ADMIN_ID:
            return []

        # Split by comma and strip whitespace
        ids_str = [id_str.strip() for id_str in self.ADMIN_ID.split(",")]

        # Filter valid IDs (allowing negative numbers for groups/channels)
        valid_ids = [int(id_str) for id_str in ids_str if id_str.lstrip("-").isdigit()]
        return valid_ids

config = Settings()
