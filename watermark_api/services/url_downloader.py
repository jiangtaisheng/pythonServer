"""URL download service for fetching remote files."""
import asyncio
import mimetypes
from pathlib import Path
from typing import Tuple, Optional
from urllib.parse import urlparse

import httpx

from config import get_settings
from utils.validators import validate_url
from utils.file_utils import generate_unique_filename


class UrlDownloader:
    """Service for downloading files from URLs."""

    def __init__(self):
        self.settings = get_settings()

    async def download(
        self,
        url: str,
        expected_type: str,
    ) -> Tuple[Path, str]:
        """
        Download file from URL.

        Args:
            url: URL to download from
            expected_type: Expected content type ('image' or 'video')

        Returns:
            Tuple of (file_path, detected_type)

        Raises:
            ValueError: If URL is invalid, download fails, or type mismatch
        """
        # Validate URL
        valid, error = validate_url(url)
        if not valid:
            raise ValueError(error)

        # Parse URL
        parsed = urlparse(url)

        try:
            async with httpx.AsyncClient(
                timeout=self.settings.url_download_timeout,
                follow_redirects=True,
                max_redirects=5,
            ) as client:
                # Send HEAD request first to check content type and size
                head_response = await client.head(url)
                head_response.raise_for_status()

                # Check content length
                content_length = int(head_response.headers.get('content-length', 0))
                if content_length > self.settings.max_url_content_length:
                    raise ValueError(
                        f"File too large: {content_length / (1024*1024):.1f}MB exceeds limit"
                    )

                # Check content type
                content_type = head_response.headers.get('content-type', '')
                detected_type = self._detect_type(content_type, url)

                if detected_type != expected_type:
                    raise ValueError(
                        f"Content type mismatch: expected {expected_type}, got {detected_type}"
                    )

                # Validate size based on type
                if expected_type == 'image' and content_length > self.settings.max_image_size_bytes:
                    raise ValueError(f"Image too large: {self.settings.max_image_size_mb}MB limit")
                elif expected_type == 'video' and content_length > self.settings.max_video_size_bytes:
                    raise ValueError(f"Video too large: {self.settings.max_video_size_mb}MB limit")

                # Download file
                response = await client.get(url)
                response.raise_for_status()

                # Determine file extension
                ext = self._get_extension(content_type, url)

                # Generate filename and save
                filename = generate_unique_filename(f"download{ext}", "url")
                file_path = self.settings.temp_path / filename

                with open(file_path, 'wb') as f:
                    f.write(response.content)

                return file_path, detected_type

        except httpx.TimeoutException:
            raise ValueError("Download timed out")
        except httpx.HTTPStatusError as e:
            raise ValueError(f"HTTP error: {e.response.status_code}")
        except httpx.RequestError as e:
            raise ValueError(f"Failed to download file from URL: {str(e)}")

    def _detect_type(self, content_type: str, url: str) -> str:
        """Detect whether content is image or video."""
        content_type = content_type.lower().split(';')[0].strip()

        # Check content-type header
        if content_type.startswith('image/'):
            return 'image'
        elif content_type.startswith('video/'):
            return 'video'

        # Fallback to URL extension
        parsed = urlparse(url)
        path = parsed.path.lower()

        image_extensions = {'.jpg', '.jpeg', '.png', '.webp', '.gif', '.bmp'}
        video_extensions = {'.mp4', '.mov', '.avi', '.mkv', '.webm', '.wmv'}

        for ext in image_extensions:
            if path.endswith(ext):
                return 'image'

        for ext in video_extensions:
            if path.endswith(ext):
                return 'video'

        # Default to image if can't determine
        return 'image'

    def _get_extension(self, content_type: str, url: str) -> str:
        """Get file extension from content type or URL."""
        content_type = content_type.lower().split(';')[0].strip()

        # Map content types to extensions
        type_to_ext = {
            'image/jpeg': '.jpg',
            'image/png': '.png',
            'image/webp': '.webp',
            'image/gif': '.gif',
            'video/mp4': '.mp4',
            'video/quicktime': '.mov',
            'video/x-msvideo': '.avi',
            'video/x-matroska': '.mkv',
            'video/webm': '.webm',
        }

        if content_type in type_to_ext:
            return type_to_ext[content_type]

        # Try to get from URL
        parsed = urlparse(url)
        path = Path(parsed.path)
        if path.suffix:
            return path.suffix.lower()

        # Default extensions
        if content_type.startswith('image/'):
            return '.jpg'
        elif content_type.startswith('video/'):
            return '.mp4'

        return '.bin'
