"""Application configuration using pydantic-settings."""
import os
from pathlib import Path
from functools import lru_cache
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings with environment variable support."""

    # Application
    app_name: str = "Watermark Removal API"
    debug: bool = False
    api_version: str = "v1"

    # Server
    host: str = "0.0.0.0"
    port: int = 8000

    # Storage
    storage_path: Path = Path("./storage")
    temp_path: Path = Path("./storage/temp")
    results_path: Path = Path("./storage/results")

    # File Limits
    max_image_size_mb: int = 20
    max_video_size_mb: int = 500
    file_retention_hours: int = 1

    # Supported formats
    allowed_image_extensions: set = {".jpg", ".jpeg", ".png", ".webp"}
    allowed_video_extensions: set = {".mp4", ".mov", ".avi", ".mkv"}

    # Redis
    redis_url: str = "redis://localhost:6379/0"

    # Celery
    celery_broker_url: str = "redis://localhost:6379/0"
    celery_result_backend: str = "redis://localhost:6379/0"

    # Watermark Processing
    use_gpu: bool = False
    model_name: str = "lama"

    # URL Download
    url_download_timeout: int = 60
    max_url_content_length: int = 500 * 1024 * 1024  # 500MB

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

    def setup_directories(self):
        """Ensure storage directories exist."""
        self.storage_path.mkdir(parents=True, exist_ok=True)
        self.temp_path.mkdir(parents=True, exist_ok=True)
        self.results_path.mkdir(parents=True, exist_ok=True)

    @property
    def max_image_size_bytes(self) -> int:
        return self.max_image_size_mb * 1024 * 1024

    @property
    def max_video_size_bytes(self) -> int:
        return self.max_video_size_mb * 1024 * 1024


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    settings = Settings()
    settings.setup_directories()
    return settings
