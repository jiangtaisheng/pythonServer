"""Video processing service for watermark removal."""
import os
import tempfile
from pathlib import Path
from typing import Optional, List, Dict, Callable

import cv2
import numpy as np

from config import get_settings
from services.image_processor import ImageProcessor


class VideoProcessor:
    """Service for processing videos and removing watermarks."""

    def __init__(self):
        self.settings = get_settings()
        self.image_processor = ImageProcessor()

    def remove_watermark(
        self,
        input_path: Path,
        mask_regions: Optional[List[Dict[str, int]]] = None,
        progress_callback: Optional[Callable[[int], None]] = None,
    ) -> Path:
        """
        Remove watermark from video by processing frame by frame.

        Args:
            input_path: Path to input video
            mask_regions: Optional list of {x, y, width, height} regions
            progress_callback: Optional callback for progress updates (0-100)

        Returns:
            Path to processed video in results directory
        """
        # Open input video
        cap = cv2.VideoCapture(str(input_path))
        if not cap.isOpened():
            raise ValueError(f"Could not open video: {input_path}")

        # Get video properties
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

        # Create output path
        output_filename = f"result_{input_path.stem}.mp4"
        output_path = self.settings.results_path / output_filename

        # Create video writer
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(str(output_path), fourcc, fps, (width, height))

        # Create mask if regions provided
        mask = None
        if mask_regions:
            mask = self._create_mask((height, width), mask_regions)

        try:
            frame_count = 0
            while True:
                ret, frame = cap.read()
                if not ret:
                    break

                # Process frame
                if mask is not None:
                    processed_frame = self._inpaint_frame(frame, mask)
                else:
                    # Auto-detect and remove watermark
                    processed_frame = self._auto_remove_watermark(frame)

                out.write(processed_frame)

                frame_count += 1

                # Report progress
                if progress_callback and total_frames > 0:
                    progress = int((frame_count / total_frames) * 100)
                    progress_callback(progress)

        finally:
            cap.release()
            out.release()

        # Re-encode with ffmpeg for better compatibility (optional)
        self._reencode_video(output_path)

        return output_path

    def _create_mask(
        self,
        shape: tuple,
        regions: List[Dict[str, int]]
    ) -> np.ndarray:
        """Create mask from rectangular regions."""
        height, width = shape
        mask = np.zeros((height, width), dtype=np.uint8)

        for region in regions:
            x = max(0, region.get('x', 0))
            y = max(0, region.get('y', 0))
            w = region.get('width', 0)
            h = region.get('height', 0)

            x2 = min(width, x + w)
            y2 = min(height, y + h)

            if x2 > x and y2 > y:
                mask[y:y2, x:x2] = 255

        return mask

    def _inpaint_frame(self, frame: np.ndarray, mask: np.ndarray) -> np.ndarray:
        """Inpaint a single frame using the provided mask."""
        return cv2.inpaint(frame, mask, inpaintRadius=3, flags=cv2.INPAINT_TELEA)

    def _auto_remove_watermark(self, frame: np.ndarray) -> np.ndarray:
        """Auto-detect and remove watermark from frame."""
        # Simplified auto-detection for video
        # Uses corner detection similar to image processor
        height, width = frame.shape[:2]
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        # Check common watermark locations
        corner_height = height // 8
        corner_width = width // 5

        mask = np.zeros((height, width), dtype=np.uint8)

        # Bottom-right corner
        br_y = height - corner_height
        br_x = width - corner_width

        # Simple text detection using edge density
        edges = cv2.Canny(gray, 100, 200)
        br_region = edges[br_y:, br_x:]

        if np.sum(br_region > 0) > (corner_height * corner_width * 0.03):
            mask[br_y:, br_x:] = 255
            kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
            mask = cv2.dilate(mask, kernel, iterations=2)
            return cv2.inpaint(frame, mask, inpaintRadius=3, flags=cv2.INPAINT_TELEA)

        return frame

    def _reencode_video(self, video_path: Path):
        """Re-encode video with ffmpeg for better compatibility."""
        try:
            import subprocess

            temp_path = video_path.with_suffix('.temp.mp4')

            # Use ffmpeg to re-encode
            cmd = [
                'ffmpeg', '-y',
                '-i', str(video_path),
                '-c:v', 'libx264',
                '-preset', 'medium',
                '-crf', '23',
                '-c:a', 'copy',
                str(temp_path)
            ]

            result = subprocess.run(
                cmd,
                capture_output=True,
                timeout=600  # 10 minute timeout
            )

            if result.returncode == 0:
                # Replace original with re-encoded version
                temp_path.replace(video_path)
            else:
                # Keep original if re-encoding failed
                if temp_path.exists():
                    temp_path.unlink()

        except (subprocess.TimeoutExpired, FileNotFoundError):
            # ffmpeg not available or timeout, keep original
            pass

    def get_video_info(self, video_path: Path) -> Dict:
        """Get video metadata."""
        cap = cv2.VideoCapture(str(video_path))
        if not cap.isOpened():
            raise ValueError(f"Could not open video: {video_path}")

        try:
            info = {
                'width': int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
                'height': int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
                'fps': cap.get(cv2.CAP_PROP_FPS),
                'frame_count': int(cap.get(cv2.CAP_PROP_FRAME_COUNT)),
                'duration': int(cap.get(cv2.CAP_PROP_FRAME_COUNT) / cap.get(cv2.CAP_PROP_FPS))
                if cap.get(cv2.CAP_PROP_FPS) > 0 else 0
            }
            return info
        finally:
            cap.release()
