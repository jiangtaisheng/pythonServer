"""API v1 router aggregation."""
from fastapi import APIRouter

from .watermark import router as watermark_router
from .files import router as files_router
from .social import router as social_router

router = APIRouter(prefix="/api/v1")

router.include_router(watermark_router)
router.include_router(files_router)
router.include_router(social_router)
