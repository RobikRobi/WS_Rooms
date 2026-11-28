from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import BaseModel


class DBconfig(BaseSettings):
    DATABASE_URL: str

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

class RedisConfig(BaseSettings):
    REDIS_URL: str = "redis://localhost:6379/0"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

class Config(BaseModel):
    db_config: DBconfig = DBconfig()
    redis_config: RedisConfig = RedisConfig()

config = Config()
