"""FastAPI dependencies."""

from fastapi import Request

from app.core.config import get_settings
from app.services.open_meteo import OpenMeteoService


def get_service(request: Request) -> OpenMeteoService:
    """Build the Open-Meteo service using the shared HTTP client."""
    return OpenMeteoService(request.app.state.http_client, get_settings())
