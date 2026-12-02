"""City search endpoint."""

from fastapi import APIRouter, Depends, Query

from app.api.deps import get_service
from app.schemas.geocoding import GeocodeResponse, GeoLocation
from app.services.open_meteo import OpenMeteoService

router = APIRouter(tags=["geocoding"])


@router.get("/geocode", response_model=GeocodeResponse)
async def geocode(
    name: str = Query(..., min_length=2, max_length=100, description="Place name"),
    count: int = Query(5, ge=1, le=20),
    language: str = Query("ru", min_length=2, max_length=5),
    service: OpenMeteoService = Depends(get_service),
) -> GeocodeResponse:
    """Return matching places for the given name."""
    results = await service.geocode(name=name, count=count, language=language)
    return GeocodeResponse(results=results)


@router.get("/reverse-geocode", response_model=GeoLocation)
async def reverse_geocode(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
    service: OpenMeteoService = Depends(get_service),
) -> GeoLocation:
    """Resolve coordinates into the nearest city/country."""
    return await service.reverse_geocode(latitude=latitude, longitude=longitude)
