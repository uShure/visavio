from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List

class Settings(BaseSettings):
    bot_token: str
    admin_id: str
    openrouter_api_key: str
    db_url: str

    model_config = SettingsConfigDict(env_file='.env', env_file_encoding='utf-8', extra='ignore')

    @property
    def admin_ids_list(self) -> List[int]:
        ids = []
        for x in self.admin_id.split(','):
            x = x.strip()
            if x.lstrip('-').isdigit():
                ids.append(int(x))
        return ids

config = Settings()
