from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import SecretStr

class Settings(BaseSettings):
    bot_token: SecretStr
    admin_id: str
    openrouter_api_key: SecretStr
    db_url: str = "sqlite+aiosqlite:///data.db"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @property
    def admin_ids_list(self) -> list[int]:
        """Returns a list of admin IDs parsed from the comma-separated string."""
        ids = []
        for admin_id in self.admin_id.split(','):
            admin_id = admin_id.strip()
            if admin_id.lstrip('-').isdigit():
                ids.append(int(admin_id))
        return ids

config = Settings()
