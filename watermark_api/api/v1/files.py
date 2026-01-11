"""File serving routes."""
from pathlib import Path

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from config import get_settings

router = APIRouter(prefix="/files", tags=["files"])


@router.get("/{filename}")
async def get_file(filename: str):
    """
    Serve a processed result file.

    - **filename**: The filename to retrieve
    """
    settings = get_settings()

    # Prevent directory traversal
    if ".." in filename or "/" in filename or "\\" in filename:
        raise HTTPException(status_code=400, detail="Invalid filename")

    # Check results directory first
    file_path = settings.results_path / filename
    if file_path.exists() and file_path.is_file():
        return FileResponse(
            path=file_path,
            filename=filename,
            media_type="application/octet-stream"
        )

    # Check temp directory as fallback
    file_path = settings.temp_path / filename
    if file_path.exists() and file_path.is_file():
        return FileResponse(
            path=file_path,
            filename=filename,
            media_type="application/octet-stream"
        )

    raise HTTPException(status_code=404, detail="File not found")
