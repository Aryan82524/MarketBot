"""Application configuration loaded from environment variables."""

from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """MarketBot application settings."""

    # App
    APP_NAME: str = "MarketBot"
    APP_ENV: str = "development"
    LOG_LEVEL: str = "info"

    # Database (defaults to SQLite for local dev — set to PostgreSQL for production)
    DATABASE_URL: str = "sqlite+aiosqlite:///./marketbot.db"

    # Redis (optional for local dev)
    REDIS_URL: str = "redis://redis:6379/0"

    # Celery (optional for local dev)
    CELERY_BROKER_URL: str = "redis://redis:6379/1"

    # AI & APIs
    ANTHROPIC_API_KEY: str = ""
    SERPAPI_KEY: str = ""

    # Notifications
    SENDGRID_API_KEY: str = ""
    SENDGRID_FROM_EMAIL: str = "marketbot@yourdomain.com"
    SLACK_WEBHOOK_URL: str = ""

    # JWT Authentication
    JWT_SECRET_KEY: str = "change-this-to-a-random-secret-key-at-least-32-chars"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_MINUTES: int = 1440

    # Frontend
    FRONTEND_URL: str = "http://localhost:3000"

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "case_sensitive": True,
    }

    @property
    def sync_database_url(self) -> str:
        """Return synchronous database URL for Alembic / Celery."""
        return self.DATABASE_URL.replace("+asyncpg", "")


@lru_cache
def get_settings() -> Settings:
    """Cached settings singleton."""
    return Settings()
