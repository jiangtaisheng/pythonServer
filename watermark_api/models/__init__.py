"""Models package - request and response schemas."""
from .request import (
    ImageWatermarkRequest,
    VideoWatermarkRequest,
    UrlWatermarkRequest,
    MaskRegion,
)
from .response import (
    ProcessingStatus,
    ImageWatermarkResponse,
    VideoWatermarkResponse,
    TaskStatusResponse,
    ErrorResponse,
)

__all__ = [
    "ImageWatermarkRequest",
    "VideoWatermarkRequest",
    "UrlWatermarkRequest",
    "MaskRegion",
    "ProcessingStatus",
    "ImageWatermarkResponse",
    "VideoWatermarkResponse",
    "TaskStatusResponse",
    "ErrorResponse",
]
