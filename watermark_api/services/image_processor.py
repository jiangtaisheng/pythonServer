"""Image processing service for watermark removal."""
import io
from pathlib import Path
from typing import Optional, List, Dict, Any

import numpy as np
from PIL import Image
import cv2

from config import get_settings


class ImageProcessor:
    """Service for processing images and removing watermarks."""

    def __init__(self):
        self.settings = get_settings()
        self._model = None

    def _load_model(self):
        """Lazy load the inpainting model."""
        if self._model is not None:
            return

        # Use OpenCV's inpainting as fallback
        # For production, integrate lama-cleaner or similar
        self._model = "opencv"

    async def remove_watermark(
        self,
        input_path: Path,
        mask_path: Optional[Path] = None,
        mask_regions: Optional[List[Dict[str, int]]] = None,
    ) -> Path:
        """
        Remove watermark from image.

        Args:
            input_path: Path to input image
            mask_path: Optional path to mask image (white = watermark area)
            mask_regions: Optional list of {x, y, width, height} regions

        Returns:
            Path to processed image in results directory
        """
        self._load_model()

        # Read input image
        image = cv2.imread(str(input_path))
        if image is None:
            raise ValueError(f"Could not read image: {input_path}")

        # Create or load mask
        if mask_path and mask_path.exists():
            mask = cv2.imread(str(mask_path), cv2.IMREAD_GRAYSCALE)
            if mask is None:
                raise ValueError(f"Could not read mask: {mask_path}")
        elif mask_regions:
            mask = self._create_mask_from_regions(image.shape[:2], mask_regions)
        else:
            # Auto-detect watermark (simplified - detect text-like regions)
            mask = self._auto_detect_watermark(image)

        # Apply inpainting
        if mask is not None and np.any(mask > 0):
            result = self._inpaint(image, mask)
        else:
            # No watermark detected, return original
            result = image

        # Save result
        output_filename = f"result_{input_path.stem}.png"
        output_path = self.settings.results_path / output_filename

        cv2.imwrite(str(output_path), result)

        return output_path

    def _create_mask_from_regions(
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

    def _auto_detect_watermark(self, image: np.ndarray) -> Optional[np.ndarray]:
        """
        Auto-detect watermark regions.

        This is a simplified detection that looks for:
        - Semi-transparent text overlays
        - High-frequency patterns in corners

        For production, use a trained watermark detection model.
        """
        height, width = image.shape[:2]
        mask = np.zeros((height, width), dtype=np.uint8)

        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        # Look for high-contrast edges that might be text
        edges = cv2.Canny(gray, 100, 200)

        # Focus on corners where watermarks are commonly placed
        corner_height = height // 6
        corner_width = width // 4

        # Check bottom-right corner (most common watermark location)
        br_region = edges[height - corner_height:, width - corner_width:]
        if np.sum(br_region > 0) > (corner_height * corner_width * 0.05):
            # Significant edges detected, mark this region
            mask[height - corner_height:, width - corner_width:] = 255

        # Check bottom-left corner
        bl_region = edges[height - corner_height:, :corner_width]
        if np.sum(bl_region > 0) > (corner_height * corner_width * 0.05):
            mask[height - corner_height:, :corner_width] = 255

        # Dilate mask to cover watermark fully
        if np.any(mask > 0):
            kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))
            mask = cv2.dilate(mask, kernel, iterations=3)

        return mask if np.any(mask > 0) else None

    def _inpaint(self, image: np.ndarray, mask: np.ndarray) -> np.ndarray:
        """
        Inpaint image to remove watermark.

        Uses OpenCV's TELEA or NS algorithm.
        For better results, integrate LaMa model.
        """
        # Ensure mask is the same size as image
        if mask.shape[:2] != image.shape[:2]:
            mask = cv2.resize(mask, (image.shape[1], image.shape[0]))

        # Use TELEA algorithm (better for larger regions)
        result = cv2.inpaint(image, mask, inpaintRadius=3, flags=cv2.INPAINT_TELEA)

        return result

    def preprocess_image(self, image: np.ndarray, max_size: int = 2048) -> np.ndarray:
        """Resize image if too large."""
        height, width = image.shape[:2]

        if max(height, width) > max_size:
            scale = max_size / max(height, width)
            new_width = int(width * scale)
            new_height = int(height * scale)
            image = cv2.resize(image, (new_width, new_height))

        return image
