import os
from dotenv import load_dotenv
from pydantic_settings import BaseSettings

# Load environment variables from .env if present
load_dotenv()

class Settings(BaseSettings):
    APP_NAME: str = "Task API (PostgreSQL + Docker Stack)"
    APP_ENV: str = "development"
    DEBUG: bool = True
    PORT: int = 8000
    
    # Storage selection: "postgres", "sqlite", or "in_memory"
    # Defaults to postgres if not explicitly specified
    REPOSITORY_TYPE: str = "postgres"
    
    # PostgreSQL settings
    POSTGRES_HOST: str = "db"
    POSTGRES_PORT: int = 5432
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "postgres"
    POSTGRES_DB: str = "tasks_db"
    DATABASE_URL: str = "postgresql://postgres:postgres@db:5432/tasks_db"
    
    # SQLite settings (fallback)
    SQLITE_DB_FILE: str = "tasks.db"
    
    # Redis settings
    REDIS_HOST: str = "redis"
    REDIS_PORT: int = 6379
    REDIS_URL: str = "redis://redis:6379/0"

    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()
