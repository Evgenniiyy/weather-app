"""Schemas for geocoding (city search)."""

from pydantic import BaseModel, Field


class GeoLocation(BaseModel):
    """A single place returned by the Open-Meteo geocoding API."""

    id: int
    name: str
    latitude: float
    longitude: float
    country: str | None = None
    admin1: str | None = None
    timezone: str | None = None


class GeocodeResponse(BaseModel):
    """Wrapper so the response shape stays stable across providers."""

    results: list[GeoLocation] = Field(default_factory=list)
