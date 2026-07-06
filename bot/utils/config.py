import os
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    bot_token: str
    admin_ids: str = ""
    openrouter_api_key: str
    db_url: str = "sqlite+aiosqlite:///data.db"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @property
    def admin_ids_list(self) -> list[int]:
        if not self.admin_ids:
            return []
        ids = []
        for admin_id in self.admin_ids.split(","):
            admin_id = admin_id.strip()
            if admin_id.lstrip('-').isdigit():
                ids.append(int(admin_id))
        return ids

config = Settings()
