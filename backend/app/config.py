from pydantic_settings import BaseSettings
from typing import List
import os


class Settings(BaseSettings):
    # Database
    database_url: str = "sqlite:///./neuralmix.db"

    # File storage
    upload_dir: str = "uploads"
    output_dir: str = "outputs"

    # Limits
    max_upload_mb: int = 50

    # Compatibility weights
    bpm_weight: float = 0.35
    key_weight: float = 0.30
    energy_weight: float = 0.20
    transition_weight: float = 0.15

    # CORS
    cors_origins: str = "http://localhost:5173,http://localhost:4173"

    # App
    app_version: str = "1.0.0"
    debug: bool = True

    @property
    def cors_origins_list(self) -> List[str]:
        return [o.strip() for o in self.cors_origins.split(",")]

    @property
    def max_upload_bytes(self) -> int:
        return self.max_upload_mb * 1024 * 1024

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()

# Ensure storage dirs exist at import time
os.makedirs(settings.upload_dir, exist_ok=True)
os.makedirs(settings.output_dir, exist_ok=True)
