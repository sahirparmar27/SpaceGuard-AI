"""Application configuration loaded strictly from environment variables."""

from functools import lru_cache
from pathlib import Path
from typing import List

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Typed runtime configuration for SpaceGuard AI."""

    model_config = SettingsConfigDict(
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    spaceguard_env: str = Field(default="development")
    nasa_api_key: str = Field(default="DEMO_KEY")
    nasa_donki_base_url: str = Field(default="https://api.nasa.gov/DONKI")
    noaa_swpc_base_url: str = Field(default="https://services.swpc.noaa.gov")

    spaceguard_db_path: str = Field(default="./data/spaceguard.db")
    spaceguard_cache_ttl_seconds: int = Field(default=300, ge=30)
    spaceguard_request_timeout_seconds: float = Field(default=15.0, gt=0)
    spaceguard_max_retries: int = Field(default=2, ge=0, le=5)

    spaceguard_cors_origins: str = Field(
        default="http://localhost:5173,http://127.0.0.1:5173"
    )

    @property
    def cors_origins_list(self) -> List[str]:
        return [
            origin.strip()
            for origin in self.spaceguard_cors_origins.split(",")
            if origin.strip()
        ]

    @property
    def resolved_db_path(self) -> Path:
        path = Path(self.spaceguard_db_path)
        if not path.is_absolute():
            backend_root = Path(__file__).resolve().parent.parent
            path = (backend_root / path).resolve()
        path.parent.mkdir(parents=True, exist_ok=True)
        return path

    @property
    def nasa_key_configured(self) -> bool:
        return bool(self.nasa_api_key and self.nasa_api_key != "DEMO_KEY")


@lru_cache
def get_settings() -> Settings:
    return Settings()
