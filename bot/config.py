from pydantic_settings import BaseSettings, SettingsConfigDict
class Settings(BaseSettings):
    BOT_TOKEN: str
    ADMIN_IDS: str # Comma-separated list of IDs
    OPENROUTER_API_KEY: str
    DB_URL: str = "sqlite+aiosqlite:///data.db"

    # Model configuration
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    @property
    def admin_ids_list(self) -> list[int]:
        ids = []
        if self.ADMIN_IDS:
            for id_str in self.ADMIN_IDS.split(","):
                clean_str = id_str.strip()
                if clean_str.lstrip('-').isdigit():
                    ids.append(int(clean_str))
        return ids

config = Settings()
