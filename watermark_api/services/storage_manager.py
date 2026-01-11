"""File storage management service."""
import os
import time
import asyncio
from pathlib import Path
from typing import Optional
from datetime import datetime

from config import get_settings


class StorageManager:
    """Manage file storage and cleanup."""

    def __init__(self):
        self.settings = get_settings()

    def setup(self):
        """Ensure storage directories exist."""
        self.settings.setup_directories()

    def get_temp_path(self, filename: str) -> Path:
        """Get full path for a temp file."""
        return self.settings.temp_path / filename

    def get_result_path(self, filename: str) -> Path:
        """Get full path for a result file."""
        return self.settings.results_path / filename

    def file_exists(self, filename: str) -> bool:
        """Check if file exists in temp or results."""
        return (
            (self.settings.temp_path / filename).exists() or
            (self.settings.results_path / filename).exists()
        )

    def get_file_path(self, filename: str) -> Optional[Path]:
        """Get path if file exists."""
        results_path = self.settings.results_path / filename
        if results_path.exists():
            return results_path

        temp_path = self.settings.temp_path / filename
        if temp_path.exists():
            return temp_path

        return None

    def cleanup_old_files(self, max_age_hours: Optional[int] = None) -> dict:
        """
        Remove files older than max_age_hours.

        Returns:
            Dict with cleanup statistics
        """
        if max_age_hours is None:
            max_age_hours = self.settings.file_retention_hours

        current_time = time.time()
        max_age_seconds = max_age_hours * 3600

        stats = {
            'temp_removed': 0,
            'results_removed': 0,
            'temp_errors': 0,
            'results_errors': 0,
        }

        # Cleanup temp directory
        stats['temp_removed'], stats['temp_errors'] = self._cleanup_directory(
            self.settings.temp_path,
            current_time,
            max_age_seconds
        )

        # Cleanup results directory
        stats['results_removed'], stats['results_errors'] = self._cleanup_directory(
            self.settings.results_path,
            current_time,
            max_age_seconds
        )

        return stats

    def _cleanup_directory(
        self,
        directory: Path,
        current_time: float,
        max_age_seconds: float
    ) -> tuple:
        """Clean old files from a directory."""
        removed = 0
        errors = 0

        if not directory.exists():
            return removed, errors

        for file_path in directory.iterdir():
            if not file_path.is_file():
                continue

            try:
                file_age = current_time - file_path.stat().st_mtime
                if file_age > max_age_seconds:
                    file_path.unlink()
                    removed += 1
            except OSError:
                errors += 1

        return removed, errors

    def get_storage_stats(self) -> dict:
        """Get storage usage statistics."""
        stats = {
            'temp': self._get_directory_stats(self.settings.temp_path),
            'results': self._get_directory_stats(self.settings.results_path),
        }
        return stats

    def _get_directory_stats(self, directory: Path) -> dict:
        """Get stats for a directory."""
        if not directory.exists():
            return {'file_count': 0, 'total_size_mb': 0}

        file_count = 0
        total_size = 0

        for file_path in directory.iterdir():
            if file_path.is_file():
                file_count += 1
                total_size += file_path.stat().st_size

        return {
            'file_count': file_count,
            'total_size_mb': round(total_size / (1024 * 1024), 2)
        }

    def delete_file(self, filename: str) -> bool:
        """Delete a specific file."""
        file_path = self.get_file_path(filename)
        if file_path and file_path.exists():
            try:
                file_path.unlink()
                return True
            except OSError:
                return False
        return False


# Global storage manager instance
storage_manager = StorageManager()
