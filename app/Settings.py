from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    DATABASE_DEFAULT: str
    MYSQL_DBNAME:str
    MYSQL_HOST:str
    MYSQL_PORT:int
    MYSQL_USER:str
    MYSQL_PASSWORD:str
    SQLITE_DB_PATH:str

    model_config = SettingsConfigDict(env_file=".env")

settings = Settings()