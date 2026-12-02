"""Weather forecast endpoint."""

from fastapi import APIRouter, Depends, Query

from app.api.deps import get_service
from app.schemas.weather import UnitSystem, WeatherResponse
from app.services.open_meteo import OpenMeteoService

router = APIRouter(tags=["weather"])


@router.get("/weather", response_model=WeatherResponse)
async def weather(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
    units: UnitSystem = Query(UnitSystem.metric),
    forecast_days: int = Query(7, ge=1, le=16),
    service: OpenMeteoService = Depends(get_service),
) -> WeatherResponse:
    """Return current, hourly and daily weather for a coordinate."""
    return await service.get_weather(
        latitude=latitude,
        longitude=longitude,
        units=units,
        forecast_days=forecast_days,
    )
