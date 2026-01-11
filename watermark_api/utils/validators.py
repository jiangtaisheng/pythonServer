"""Input validators for API requests."""
import re
from typing import Tuple
from urllib.parse import urlparse

from config import get_settings


def validate_sid(sid: str) -> Tuple[bool, str]:
    """Validate session/request ID format."""
    if not sid:
        return False, "sid is required"

    if len(sid) < 1 or len(sid) > 128:
        return False, "sid must be between 1 and 128 characters"

    # Allow alphanumeric, dash, underscore
    if not re.match(r'^[a-zA-Z0-9_-]+$', sid):
        return False, "sid contains invalid characters"

    return True, ""


def validate_url(url: str) -> Tuple[bool, str]:
    """Validate URL for security (prevent SSRF)."""
    if not url:
        return False, "URL is required"

    try:
        parsed = urlparse(str(url))
    except Exception:
        return False, "Invalid URL format"

    # Only allow http and https
    if parsed.scheme not in ('http', 'https'):
        return False, "Only HTTP/HTTPS URLs are allowed"

    # Block private IP ranges
    hostname = parsed.hostname or ""
    blocked_hosts = [
        'localhost',
        '127.0.0.1',
        '0.0.0.0',
        '::1',
    ]

    if hostname.lower() in blocked_hosts:
        return False, "Access to local addresses is not allowed"

    # Block private IP ranges
    private_patterns = [
        r'^10\.',
        r'^172\.(1[6-9]|2[0-9]|3[0-1])\.',
        r'^192\.168\.',
        r'^169\.254\.',
    ]

    for pattern in private_patterns:
        if re.match(pattern, hostname):
            return False, "Access to private IP addresses is not allowed"

    return True, ""


def validate_content_type(content_type: str, expected_type: str) -> Tuple[bool, str]:
    """Validate content type matches expected type."""
    settings = get_settings()

    image_types = {'image/jpeg', 'image/png', 'image/webp'}
    video_types = {'video/mp4', 'video/quicktime', 'video/x-msvideo', 'video/x-matroska'}

    if expected_type == "image":
        if content_type not in image_types:
            return False, f"Expected image type, got {content_type}"
    elif expected_type == "video":
        if content_type not in video_types:
            return False, f"Expected video type, got {content_type}"

    return True, ""
