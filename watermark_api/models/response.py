"""Response models for watermark removal API."""
from typing import Optional
from enum import Enum
from pydantic import BaseModel, Field


class ProcessingStatus(str, Enum):
    """Status values for processing requests."""
    SUCCESS = "success"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    ERROR = "error"


class ImageWatermarkResponse(BaseModel):
    """Response model for image watermark removal."""
    sid: str = Field(..., description="Request tracking identifier")
    status: ProcessingStatus = Field(..., description="Processing status")
    result_url: Optional[str] = Field(default=None, description="URL to download processed image")
    message: Optional[str] = Field(default=None, description="Error or status message")


class VideoWatermarkResponse(BaseModel):
    """Response model for video watermark removal."""
    sid: str = Field(..., description="Request tracking identifier")
    task_id: str = Field(..., description="Async task identifier")
    status: ProcessingStatus = Field(..., description="Processing status")
    message: Optional[str] = Field(default=None, description="Status message")


class TaskStatusResponse(BaseModel):
    """Response model for task status query."""
    task_id: str = Field(..., description="Task identifier")
    status: ProcessingStatus = Field(..., description="Current processing status")
    progress: int = Field(default=0, ge=0, le=100, description="Progress percentage")
    result_url: Optional[str] = Field(default=None, description="URL to download result")
    message: Optional[str] = Field(default=None, description="Status or error message")


class ErrorResponse(BaseModel):
    """Standard error response."""
    sid: Optional[str] = Field(default=None, description="Request tracking identifier")
    status: ProcessingStatus = Field(default=ProcessingStatus.ERROR)
    message: str = Field(..., description="Error description")
    detail: Optional[str] = Field(default=None, description="Detailed error info")
