"""Liveness endpoint."""

from fastapi import APIRouter

from app import __version__
from app.core.config import get_settings
from app.schemas.health import HealthResponse

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    """Report that the service is up."""
    settings = get_settings()
    return HealthResponse(
        status="ok",
        environment=settings.app_env,
        version=__version__,
    )
