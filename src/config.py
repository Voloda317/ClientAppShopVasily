from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    LOG_FILE: str
    LOG_LEVEL: str
    HOST: str
    PORT: int
    SERVER_URL: str 

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8"
    )

settings = Settings()