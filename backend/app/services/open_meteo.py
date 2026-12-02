"""Client for the Open-Meteo forecast and geocoding APIs."""

from __future__ import annotations

import logging
from typing import Any

import httpx

from app.core.config import Settings
from app.core.exceptions import UpstreamServiceError
from app.schemas.geocoding import GeoLocation
from app.schemas.weather import UnitSystem, WeatherResponse

logger = logging.getLogger(__name__)

_CURRENT_FIELDS = (
    "temperature_2m,relative_humidity_2m,apparent_temperature,"
    "is_day,precipitation,weather_code,wind_speed_10m"
)
_HOURLY_FIELDS = "temperature_2m,precipitation_probability,weather_code"
_DAILY_FIELDS = (
    "weather_code,temperature_2m_max,temperature_2m_min,"
    "precipitation_probability_max,sunrise,sunset"
)


class OpenMeteoService:
    """Thin, typed wrapper around the Open-Meteo HTTP APIs."""

    def __init__(self, client: httpx.AsyncClient, settings: Settings) -> None:
        self._client = client
        self._settings = settings

    async def geocode(self, name: str, count: int, language: str) -> list[GeoLocation]:
        """Resolve a place name into a list of candidate locations."""
        params: dict[str, Any] = {
            "name": name,
            "count": count,
            "language": language,
            "format": "json",
        }
        data = await self._get_json(f"{self._settings.geocoding_base_url}/search", params)
        items = data.get("results") or []
        return [GeoLocation.model_validate(item) for item in items]

    async def reverse_geocode(self, latitude: float, longitude: float) -> GeoLocation:
        """Resolve coordinates into the nearest place using Nominatim (OSM)."""
        params: dict[str, Any] = {
            "lat": latitude,
            "lon": longitude,
            "format": "jsonv2",
            "zoom": 10,
            "addressdetails": 1,
            "accept-language": "ru",
        }
        headers = {
            "User-Agent": self._settings.nominatim_user_agent,
            "Accept-Language": "ru",
        }
        data = await self._get_json(
            f"{self._settings.nominatim_base_url}/reverse", params, headers=headers
        )
        if not data or data.get("error"):
            raise UpstreamServiceError("nominatim", "location not found")

        address = data.get("address") or {}
        display_name = data.get("display_name") or ""
        name = (
            address.get("city")
            or address.get("town")
            or address.get("village")
            or address.get("municipality")
            or address.get("county")
            or display_name.split(",")[0].strip()
        )
        return GeoLocation(
            id=int(data.get("place_id") or 0),
            name=name or "Unknown",
            latitude=float(data.get("lat") or latitude),
            longitude=float(data.get("lon") or longitude),
            country=address.get("country"),
            admin1=address.get("state") or address.get("region"),
            timezone=None,
        )

    async def get_weather(
        self,
        latitude: float,
        longitude: float,
        units: UnitSystem,
        forecast_days: int,
    ) -> WeatherResponse:
        """Fetch current, hourly and daily forecast data for a coordinate."""
        params: dict[str, Any] = {
            "latitude": latitude,
            "longitude": longitude,
            "current": _CURRENT_FIELDS,
            "hourly": _HOURLY_FIELDS,
            "daily": _DAILY_FIELDS,
            "timezone": "auto",
            "forecast_days": forecast_days,
        }
        params.update(self._unit_params(units))
        if self._settings.open_meteo_api_key:
            params["apikey"] = self._settings.open_meteo_api_key

        data = await self._get_json(f"{self._settings.open_meteo_base_url}/forecast", params)
        return WeatherResponse.model_validate(data)

    @staticmethod
    def _unit_params(units: UnitSystem) -> dict[str, str]:
        if units is UnitSystem.imperial:
            return {
                "temperature_unit": "fahrenheit",
                "wind_speed_unit": "mph",
                "precipitation_unit": "inch",
            }
        return {
            "temperature_unit": "celsius",
            "wind_speed_unit": "kmh",
            "precipitation_unit": "mm",
        }

    async def _get_json(
        self,
        url: str,
        params: dict[str, Any],
        headers: dict[str, str] | None = None,
    ) -> dict[str, Any]:
        try:
            response = await self._client.get(url, params=params, headers=headers)
            response.raise_for_status()
        except httpx.HTTPStatusError as exc:
            logger.warning("Open-Meteo returned %s for %s", exc.response.status_code, url)
            raise UpstreamServiceError(
                "open-meteo", f"upstream responded with {exc.response.status_code}"
            ) from exc
        except httpx.HTTPError as exc:
            logger.warning("Open-Meteo request failed: %s", exc)
            raise UpstreamServiceError("open-meteo", "upstream is unreachable") from exc

        try:
            payload = response.json()
        except ValueError as exc:
            raise UpstreamServiceError("open-meteo", "invalid JSON from upstream") from exc

        if not isinstance(payload, dict):
            raise UpstreamServiceError("open-meteo", "unexpected response shape")
        return payload
