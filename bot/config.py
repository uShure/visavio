from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    bot_token: str
    admin_ids: str
    database_url: str = "sqlite+aiosqlite:///data.db"
    openrouter_api_key: str

    model_config = SettingsConfigDict(env_file='.env', env_file_encoding='utf-8', extra='ignore')

    @property
    def admin_ids_list(self) -> list[int]:
        ids = self.admin_ids.split(',')
        return [int(id_str.strip()) for id_str in ids if id_str.strip().lstrip('-').isdigit()]

config = Settings()
