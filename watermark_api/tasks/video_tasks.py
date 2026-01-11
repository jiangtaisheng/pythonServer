"""Celery tasks for async video processing."""
from pathlib import Path
from typing import Optional, List, Dict

from celery import Celery
from celery.result import AsyncResult

from config import get_settings
from models.response import ProcessingStatus, TaskStatusResponse

settings = get_settings()

# Create Celery app
celery_app = Celery(
    'watermark_tasks',
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
)

# Configure Celery
celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    task_track_started=True,
    result_extended=True,
)


@celery_app.task(bind=True, name='process_video')
def process_video_task(
    self,
    input_path: str,
    mask_regions: Optional[List[Dict[str, int]]],
    sid: str,
):
    """
    Async task for video watermark removal.

    Args:
        input_path: Path to input video file
        mask_regions: Optional list of regions to remove
        sid: Request tracking identifier
    """
    from services.video_processor import VideoProcessor

    input_path = Path(input_path)
    processor = VideoProcessor()

    def update_progress(progress: int):
        """Update task progress."""
        self.update_state(
            state='PROGRESS',
            meta={
                'progress': progress,
                'sid': sid,
                'status': 'processing'
            }
        )

    try:
        # Process video
        result_path = processor.remove_watermark(
            input_path=input_path,
            mask_regions=mask_regions,
            progress_callback=update_progress
        )

        # Cleanup input file
        if input_path.exists():
            input_path.unlink(missing_ok=True)

        return {
            'status': 'completed',
            'result_filename': result_path.name,
            'sid': sid,
            'progress': 100
        }

    except Exception as e:
        # Cleanup on error
        if input_path.exists():
            input_path.unlink(missing_ok=True)

        return {
            'status': 'failed',
            'error': str(e),
            'sid': sid,
            'progress': 0
        }


def get_task_status(task_id: str) -> Optional[TaskStatusResponse]:
    """
    Get the status of a video processing task.

    Args:
        task_id: Celery task ID

    Returns:
        TaskStatusResponse or None if task not found
    """
    try:
        result = AsyncResult(task_id, app=celery_app)
    except Exception:
        return None

    if result.state == 'PENDING':
        # Task not found or not started
        return TaskStatusResponse(
            task_id=task_id,
            status=ProcessingStatus.PROCESSING,
            progress=0,
            message="Task is queued"
        )

    elif result.state == 'PROGRESS':
        # Task in progress
        info = result.info or {}
        return TaskStatusResponse(
            task_id=task_id,
            status=ProcessingStatus.PROCESSING,
            progress=info.get('progress', 0),
            message="Processing video"
        )

    elif result.state == 'SUCCESS':
        # Task completed
        info = result.result or {}
        status = info.get('status', 'completed')

        if status == 'completed':
            settings = get_settings()
            result_filename = info.get('result_filename', '')
            result_url = f"/api/v1/files/{result_filename}" if result_filename else None

            return TaskStatusResponse(
                task_id=task_id,
                status=ProcessingStatus.COMPLETED,
                progress=100,
                result_url=result_url,
                message="Processing completed"
            )
        else:
            return TaskStatusResponse(
                task_id=task_id,
                status=ProcessingStatus.FAILED,
                progress=0,
                message=info.get('error', 'Processing failed')
            )

    elif result.state == 'FAILURE':
        # Task failed
        return TaskStatusResponse(
            task_id=task_id,
            status=ProcessingStatus.FAILED,
            progress=0,
            message=str(result.result) if result.result else "Task failed"
        )

    else:
        # Unknown state
        return TaskStatusResponse(
            task_id=task_id,
            status=ProcessingStatus.PROCESSING,
            progress=0,
            message=f"Task state: {result.state}"
        )
