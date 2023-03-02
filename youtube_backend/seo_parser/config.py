from pydantic import BaseSettings, SecretStr


class Settings(BaseSettings):
    api_id: SecretStr
    bot_username: SecretStr
    api_hash: SecretStr
    session: SecretStr
    char_filter: str | None
    split_string: str

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


config = Settings()
