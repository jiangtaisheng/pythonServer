"""Watermark removal API routes."""
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Request
from fastapi.responses import FileResponse

from models import (
    ImageWatermarkResponse,
    VideoWatermarkResponse,
    UrlWatermarkRequest,
    TaskStatusResponse,
    ProcessingStatus,
    MaskRegion,
)
from services.image_processor import ImageProcessor
from services.video_processor import VideoProcessor
from services.url_downloader import UrlDownloader
from utils import (
    is_allowed_image,
    is_allowed_video,
    save_upload_file,
    get_result_url,
    validate_file_size,
    validate_sid,
)
from config import get_settings
from tasks.video_tasks import process_video_task, get_task_status

router = APIRouter(prefix="/watermark", tags=["watermark"])

image_processor = ImageProcessor()
video_processor = VideoProcessor()
url_downloader = UrlDownloader()


@router.post("/image", response_model=ImageWatermarkResponse)
async def remove_image_watermark(
    request: Request,
    sid: str = Form(..., description="Request tracking identifier"),
    file: UploadFile = File(..., description="Image file to process"),
    mask: Optional[UploadFile] = File(default=None, description="Optional mask image"),
):
    """
    Remove watermark from an uploaded image.

    - **sid**: Request tracking identifier (required)
    - **file**: Image file (JPG, PNG, WebP, max 20MB)
    - **mask**: Optional binary mask indicating watermark regions
    """
    # Validate sid
    valid, error = validate_sid(sid)
    if not valid:
        raise HTTPException(status_code=422, detail=error)

    # Validate file format
    if not file.filename or not is_allowed_image(file.filename):
        return ImageWatermarkResponse(
            sid=sid,
            status=ProcessingStatus.ERROR,
            message="Unsupported image format. Allowed: JPG, PNG, WebP"
        )

    # Read file content
    content = await file.read()

    # Validate file size
    valid, error = validate_file_size(len(content), "image")
    if not valid:
        return ImageWatermarkResponse(
            sid=sid,
            status=ProcessingStatus.ERROR,
            message=error
        )

    # Save uploaded file
    input_path = await save_upload_file(content, file.filename, "temp")

    # Read mask if provided
    mask_path = None
    if mask and mask.filename:
        mask_content = await mask.read()
        mask_path = await save_upload_file(mask_content, mask.filename, "temp")

    try:
        # Process image
        result_path = await image_processor.remove_watermark(
            input_path=input_path,
            mask_path=mask_path
        )

        # Generate result URL
        base_url = str(request.base_url).rstrip('/')
        result_url = get_result_url(result_path.name, base_url)

        return ImageWatermarkResponse(
            sid=sid,
            status=ProcessingStatus.SUCCESS,
            result_url=result_url
        )

    except Exception as e:
        return ImageWatermarkResponse(
            sid=sid,
            status=ProcessingStatus.ERROR,
            message=f"Processing failed: {str(e)}"
        )
    finally:
        # Cleanup temp input file
        if input_path.exists():
            input_path.unlink(missing_ok=True)
        if mask_path and mask_path.exists():
            mask_path.unlink(missing_ok=True)


@router.post("/video", response_model=VideoWatermarkResponse)
async def remove_video_watermark(
    request: Request,
    sid: str = Form(..., description="Request tracking identifier"),
    file: UploadFile = File(..., description="Video file to process"),
    mask_regions: Optional[str] = Form(default=None, description="JSON array of mask regions"),
):
    """
    Remove watermark from an uploaded video (async processing).

    - **sid**: Request tracking identifier (required)
    - **file**: Video file (MP4, MOV, AVI, max 500MB)
    - **mask_regions**: Optional JSON array of {x, y, width, height} regions
    """
    # Validate sid
    valid, error = validate_sid(sid)
    if not valid:
        raise HTTPException(status_code=422, detail=error)

    # Validate file format
    if not file.filename or not is_allowed_video(file.filename):
        return VideoWatermarkResponse(
            sid=sid,
            task_id="",
            status=ProcessingStatus.ERROR,
            message="Unsupported video format. Allowed: MP4, MOV, AVI"
        )

    # Read file content
    content = await file.read()

    # Validate file size
    valid, error = validate_file_size(len(content), "video")
    if not valid:
        return VideoWatermarkResponse(
            sid=sid,
            task_id="",
            status=ProcessingStatus.ERROR,
            message=error
        )

    # Save uploaded file
    input_path = await save_upload_file(content, file.filename, "temp")

    # Parse mask regions if provided
    import json
    regions = None
    if mask_regions:
        try:
            regions = json.loads(mask_regions)
        except json.JSONDecodeError:
            return VideoWatermarkResponse(
                sid=sid,
                task_id="",
                status=ProcessingStatus.ERROR,
                message="Invalid mask_regions JSON format"
            )

    # Create async task
    task = process_video_task.delay(
        str(input_path),
        regions,
        sid
    )

    return VideoWatermarkResponse(
        sid=sid,
        task_id=task.id,
        status=ProcessingStatus.PROCESSING,
        message="Video processing started"
    )


@router.post("/url", response_model=ImageWatermarkResponse | VideoWatermarkResponse)
async def remove_watermark_from_url(
    request: Request,
    body: UrlWatermarkRequest,
):
    """
    Remove watermark from a file at the given URL.

    - **sid**: Request tracking identifier (required)
    - **url**: URL of the image or video to process
    - **type**: Content type - 'image' or 'video'
    - **mask_regions**: Optional list of regions to remove
    """
    # Validate sid
    valid, error = validate_sid(body.sid)
    if not valid:
        raise HTTPException(status_code=422, detail=error)

    # Download file from URL
    try:
        file_path, detected_type = await url_downloader.download(
            str(body.url),
            expected_type=body.type
        )
    except ValueError as e:
        if body.type == "image":
            return ImageWatermarkResponse(
                sid=body.sid,
                status=ProcessingStatus.ERROR,
                message=str(e)
            )
        else:
            return VideoWatermarkResponse(
                sid=body.sid,
                task_id="",
                status=ProcessingStatus.ERROR,
                message=str(e)
            )

    # Process based on type
    if body.type == "image":
        try:
            mask_path = None
            result_path = await image_processor.remove_watermark(
                input_path=file_path,
                mask_path=mask_path,
                mask_regions=[r.model_dump() for r in body.mask_regions] if body.mask_regions else None
            )

            base_url = str(request.base_url).rstrip('/')
            result_url = get_result_url(result_path.name, base_url)

            return ImageWatermarkResponse(
                sid=body.sid,
                status=ProcessingStatus.SUCCESS,
                result_url=result_url
            )
        except Exception as e:
            return ImageWatermarkResponse(
                sid=body.sid,
                status=ProcessingStatus.ERROR,
                message=f"Processing failed: {str(e)}"
            )
        finally:
            if file_path.exists():
                file_path.unlink(missing_ok=True)
    else:
        # Video - async processing
        regions = [r.model_dump() for r in body.mask_regions] if body.mask_regions else None
        task = process_video_task.delay(
            str(file_path),
            regions,
            body.sid
        )

        return VideoWatermarkResponse(
            sid=body.sid,
            task_id=task.id,
            status=ProcessingStatus.PROCESSING,
            message="Video processing started"
        )


@router.get("/task/{task_id}", response_model=TaskStatusResponse)
async def get_video_task_status(task_id: str):
    """
    Get the status of a video processing task.

    - **task_id**: The task identifier returned from video processing
    """
    status = get_task_status(task_id)

    if status is None:
        raise HTTPException(status_code=404, detail="Task not found")

    return status
