"""Request models for watermark removal API."""
from typing import Optional, List
from pydantic import BaseModel, Field, HttpUrl


class ImageWatermarkRequest(BaseModel):
    """Request model for image watermark removal (form data)."""
    sid: str = Field(..., description="Request tracking identifier")


class MaskRegion(BaseModel):
    """Define a rectangular region for watermark mask."""
    x: int = Field(..., ge=0, description="X coordinate of top-left corner")
    y: int = Field(..., ge=0, description="Y coordinate of top-left corner")
    width: int = Field(..., gt=0, description="Width of the region")
    height: int = Field(..., gt=0, description="Height of the region")


class VideoWatermarkRequest(BaseModel):
    """Request model for video watermark removal (form data)."""
    sid: str = Field(..., description="Request tracking identifier")
    mask_regions: Optional[List[MaskRegion]] = Field(
        default=None,
        description="Optional list of regions to remove"
    )


class UrlWatermarkRequest(BaseModel):
    """Request model for URL-based watermark removal."""
    sid: str = Field(..., description="Request tracking identifier")
    url: HttpUrl = Field(..., description="URL of the image or video to process")
    type: str = Field(..., pattern="^(image|video)$", description="Content type: 'image' or 'video'")
    mask_regions: Optional[List[MaskRegion]] = Field(
        default=None,
        description="Optional list of regions to remove"
    )
