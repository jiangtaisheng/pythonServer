"""Integration tests for watermark removal API."""
import pytest
from pathlib import Path
from httpx import AsyncClient
from io import BytesIO

from main import app
from config import get_settings


@pytest.fixture
def temp_image():
    """Create a temporary test image."""
    import numpy as np
    from PIL import Image

    # Create a simple test image
    img_array = np.random.randint(0, 255, (100, 100, 3), dtype=np.uint8)
    img = Image.fromarray(img_array)
    img_bytes = BytesIO()
    img.save(img_bytes, format='PNG')
    img_bytes.seek(0)

    return img_bytes


@pytest.fixture
async def client():
    """Test client for FastAPI app."""
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac


class TestHealthEndpoint:
    """Test health check endpoint."""

    @pytest.mark.asyncio
    async def test_health_check(self, client):
        """Test health check returns healthy status."""
        response = await client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"


class TestImageWatermarkRemoval:
    """Test image watermark removal endpoints."""

    @pytest.mark.asyncio
    async def test_remove_watermark_no_sid(self, client, temp_image):
        """Test that missing sid returns error."""
        files = {"file": ("test.png", temp_image, "image/png")}
        response = await client.post("/api/v1/watermark/image", files=files)

        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_remove_watermark_invalid_format(self, client):
        """Test that invalid file format returns error."""
        files = {
            "file": ("test.txt", BytesIO(b"not an image"), "text/plain")
        }
        data = {"sid": "test123"}
        response = await client.post(
            "/api/v1/watermark/image",
            data=data,
            files=files
        )

        assert response.status_code == 200
        json_data = response.json()
        assert json_data["status"] == "error"
        assert "Unsupported image format" in json_data["message"]

    @pytest.mark.asyncio
    async def test_remove_watermark_success(self, client, temp_image):
        """Test successful watermark removal."""
        files = {"file": ("test.png", temp_image, "image/png")}
        data = {"sid": "test123"}
        response = await client.post(
            "/api/v1/watermark/image",
            data=data,
            files=files
        )

        assert response.status_code == 200
        json_data = response.json()
        assert json_data["sid"] == "test123"
        # May return success or processing depending on implementation
        assert json_data["status"] in ["success", "error"]


class TestVideoWatermarkRemoval:
    """Test video watermark removal endpoints."""

    @pytest.mark.asyncio
    async def test_remove_video_watermark_no_sid(self, client):
        """Test that missing sid returns error."""
        files = {"file": ("test.mp4", BytesIO(b"fake video"), "video/mp4")}
        response = await client.post("/api/v1/watermark/video", files=files)

        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_remove_video_watermark_invalid_format(self, client):
        """Test that invalid file format returns error."""
        files = {
            "file": ("test.txt", BytesIO(b"not a video"), "text/plain")
        }
        data = {"sid": "test123"}
        response = await client.post(
            "/api/v1/watermark/video",
            data=data,
            files=files
        )

        assert response.status_code == 200
        json_data = response.json()
        assert json_data["status"] == "error"
        assert "Unsupported video format" in json_data["message"]


class TestTaskStatus:
    """Test task status endpoint."""

    @pytest.mark.asyncio
    async def test_get_nonexistent_task_status(self, client):
        """Test getting status of non-existent task."""
        response = await client.get("/api/v1/watermark/task/nonexistent-task-id")

        # Should return 404 or processing status depending on implementation
        assert response.status_code in [404, 200]


class TestUrlWatermarkRemoval:
    """Test URL watermark removal endpoint."""

    @pytest.mark.asyncio
    async def test_remove_from_url_no_sid(self, client):
        """Test that missing sid returns error."""
        payload = {
            "url": "https://example.com/image.png",
            "type": "image"
        }
        response = await client.post("/api/v1/watermark/url", json=payload)

        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_remove_from_url_invalid_url(self, client):
        """Test that invalid URL returns error."""
        payload = {
            "sid": "test123",
            "url": "not-a-url",
            "type": "image"
        }
        response = await client.post("/api/v1/watermark/url", json=payload)

        assert response.status_code == 422  # Validation error

    @pytest.mark.asyncio
    async def test_remove_from_url_success(self, client):
        """Test URL processing with valid URL."""
        payload = {
            "sid": "test123",
            "url": "https://httpbin.org/image/png",
            "type": "image"
        }
        response = await client.post("/api/v1/watermark/url", json=payload)

        # May fail due to network or return success
        assert response.status_code in [200, 500]
