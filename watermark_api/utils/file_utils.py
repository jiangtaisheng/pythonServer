"""File utility functions."""
import os
import uuid
import time
import asyncio
from pathlib import Path
from typing import Optional, Tuple

import aiofiles
from config import get_settings


def generate_unique_filename(original_filename: str, prefix: str = "") -> str:
    """Generate a unique filename preserving the original extension."""
    ext = Path(original_filename).suffix.lower()
    unique_id = str(uuid.uuid4())[:8]
    timestamp = int(time.time())
    if prefix:
        return f"{prefix}_{timestamp}_{unique_id}{ext}"
    return f"{timestamp}_{unique_id}{ext}"


def get_file_extension(filename: str) -> str:
    """Get lowercase file extension."""
    return Path(filename).suffix.lower()


def is_allowed_image(filename: str) -> bool:
    """Check if file is an allowed image format."""
    settings = get_settings()
    return get_file_extension(filename) in settings.allowed_image_extensions


def is_allowed_video(filename: str) -> bool:
    """Check if file is an allowed video format."""
    settings = get_settings()
    return get_file_extension(filename) in settings.allowed_video_extensions


async def save_upload_file(
    file_content: bytes,
    filename: str,
    subdir: str = "temp"
) -> Path:
    """Save uploaded file to storage."""
    settings = get_settings()

    if subdir == "temp":
        base_path = settings.temp_path
    else:
        base_path = settings.results_path

    unique_name = generate_unique_filename(filename)
    file_path = base_path / unique_name

    async with aiofiles.open(file_path, 'wb') as f:
        await f.write(file_content)

    return file_path


def get_result_url(filename: str, base_url: str = "") -> str:
    """Generate URL for accessing result file."""
    return f"{base_url}/api/v1/files/{filename}"


def cleanup_old_files(directory: Path, max_age_hours: int = 1) -> int:
    """Remove files older than max_age_hours. Returns count of removed files."""
    if not directory.exists():
        return 0

    current_time = time.time()
    max_age_seconds = max_age_hours * 3600
    removed_count = 0

    for file_path in directory.iterdir():
        if file_path.is_file():
            file_age = current_time - file_path.stat().st_mtime
            if file_age > max_age_seconds:
                try:
                    file_path.unlink()
                    removed_count += 1
                except OSError:
                    pass

    return removed_count


def get_file_size(file_path: Path) -> int:
    """Get file size in bytes."""
    return file_path.stat().st_size if file_path.exists() else 0


def validate_file_size(size: int, file_type: str) -> Tuple[bool, str]:
    """Validate file size against limits."""
    settings = get_settings()

    if file_type == "image":
        max_size = settings.max_image_size_bytes
        max_mb = settings.max_image_size_mb
    else:
        max_size = settings.max_video_size_bytes
        max_mb = settings.max_video_size_mb

    if size > max_size:
        return False, f"File size exceeds limit ({max_mb}MB)"

    return True, ""
