from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    BOT_TOKEN: str
    ADMIN_IDS: str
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
        for x in self.ADMIN_IDS.split(","):
            x = x.strip()
            if x.lstrip('-').isdigit():
                ids.append(int(x))
        return ids

config = Settings()
