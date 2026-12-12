from functools import lru_cache
from typing import List

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables / backend/.env."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    APP_NAME: str = "Autonomous AI Digital Marketing Strategist"
    API_V1_PREFIX: str = "/api/v1"
    ENVIRONMENT: str = "development"

    DATABASE_URL: str = Field(
        default="postgresql+psycopg://spark_user:spark_password@localhost:5432/spark_strategist"
    )

    JWT_SECRET_KEY: str = Field(default="dev-only-change-in-production-secret-key-min-32-chars")
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440

    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-2.5-flash"

    SEARCH_PROVIDER: str = "serper"  # serper | tavily
    SEARCH_API_KEY: str = ""

    SEO_DATA_PROVIDER: str = "none"  # none | serpapi
    SEO_API_KEY: str = ""

    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"

    @property
    def cors_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]

    @property
    def gemini_configured(self) -> bool:
        return bool(self.GEMINI_API_KEY and self.GEMINI_API_KEY.strip())

    @property
    def search_configured(self) -> bool:
        return bool(self.SEARCH_API_KEY and self.SEARCH_API_KEY.strip())

    @property
    def seo_provider_configured(self) -> bool:
        return bool(
            self.SEO_API_KEY
            and self.SEO_API_KEY.strip()
            and self.SEO_DATA_PROVIDER.lower() != "none"
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()
