import os
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "DB Analytics Query Platform"
    secret_key: str = os.getenv("SECRET_KEY", "your-secret-key-here-at-least-32-characters-long")
    access_token_expire_minutes: int = 60
    algorithm: str = "HS256"
    database_url: str = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./app.db")

    class Config:
        env_file = ".env"


settings = Settings()
