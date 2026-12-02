"""Unit tests for the Open-Meteo service layer (mocked HTTP)."""

import httpx
import pytest
import respx

from app.core.config import Settings
from app.core.exceptions import UpstreamServiceError
from app.schemas.weather import UnitSystem
from app.services.open_meteo import OpenMeteoService

WEATHER_PAYLOAD = {
    "latitude": 55.75,
    "longitude": 37.61,
    "timezone": "Europe/Moscow",
    "timezone_abbreviation": "MSK",
    "elevation": 150.0,
    "current_units": {
        "time": "iso8601",
        "temperature_2m": "°C",
        "wind_speed_10m": "км/ч",
    },
    "current": {
        "time": "2026-12-02T12:00",
        "temperature_2m": -3.0,
        "apparent_temperature": -7.0,
        "relative_humidity_2m": 80,
        "precipitation": 0.0,
        "weather_code": 71,
        "wind_speed_10m": 12.0,
        "is_day": 1,
    },
    "hourly_units": {"temperature_2m": "°C"},
    "hourly": {
        "time": ["2026-12-02T12:00", "2026-12-02T13:00"],
        "temperature_2m": [-3.0, -2.0],
        "precipitation_probability": [10, 20],
        "weather_code": [71, 71],
    },
    "daily_units": {"temperature_2m_max": "°C"},
    "daily": {
        "time": ["2026-12-02"],
        "weather_code": [71],
        "temperature_2m_max": [-1.0],
        "temperature_2m_min": [-5.0],
        "precipitation_probability_max": [20],
        "sunrise": ["2026-12-02T08:30"],
        "sunset": ["2026-12-02T16:00"],
    },
}


def make_settings(**overrides) -> Settings:
    defaults = {
        "open_meteo_base_url": "https://weather.test/v1",
        "geocoding_base_url": "https://geo.test/v1",
        "nominatim_base_url": "https://nominatim.test",
        "nominatim_user_agent": "TestAgent/1.0 (https://example.test)",
        "open_meteo_api_key": "",
    }
    defaults.update(overrides)
    return Settings(**defaults)


async def test_geocode_parses_locations() -> None:
    settings = make_settings()
    async with httpx.AsyncClient() as client:
        service = OpenMeteoService(client, settings)
        with respx.mock(assert_all_called=True) as mock:
            route = mock.get("https://geo.test/v1/search").mock(
                return_value=httpx.Response(
                    200,
                    json={
                        "results": [
                            {
                                "id": 1,
                                "name": "Москва",
                                "latitude": 55.75,
                                "longitude": 37.61,
                                "country": "Россия",
                                "admin1": "Москва",
                                "timezone": "Europe/Moscow",
                            }
                        ]
                    },
                )
            )
            locations = await service.geocode("Москва", 5, "ru")

    assert len(locations) == 1
    assert locations[0].name == "Москва"
    assert route.called
    assert route.calls.last.request.url.params["name"] == "Москва"


async def test_geocode_handles_empty_results() -> None:
    settings = make_settings()
    async with httpx.AsyncClient() as client:
        service = OpenMeteoService(client, settings)
        with respx.mock:
            respx.get("https://geo.test/v1/search").mock(return_value=httpx.Response(200, json={}))
            locations = await service.geocode("Nowhere", 5, "ru")

    assert locations == []


async def test_reverse_geocode_parses_location() -> None:
    settings = make_settings()
    async with httpx.AsyncClient() as client:
        service = OpenMeteoService(client, settings)
        with respx.mock(assert_all_called=True) as mock:
            route = mock.get("https://nominatim.test/reverse").mock(
                return_value=httpx.Response(
                    200,
                    json={
                        "place_id": 524901,
                        "lat": "55.75204",
                        "lon": "37.61781",
                        "display_name": "Москва, Россия",
                        "address": {
                            "city": "Москва",
                            "state": "Москва",
                            "country": "Россия",
                        },
                    },
                )
            )
            location = await service.reverse_geocode(55.75, 37.61)

    assert location.name == "Москва"
    assert location.country == "Россия"
    assert location.admin1 == "Москва"
    assert route.calls.last.request.headers["User-Agent"] == settings.nominatim_user_agent


async def test_reverse_geocode_raises_on_upstream_error() -> None:
    settings = make_settings()
    async with httpx.AsyncClient() as client:
        service = OpenMeteoService(client, settings)
        with respx.mock:
            respx.get("https://nominatim.test/reverse").mock(
                return_value=httpx.Response(200, json={"error": "Unable to geocode"})
            )
            with pytest.raises(UpstreamServiceError):
                await service.reverse_geocode(0.0, 0.0)


async def test_get_weather_returns_normalized_response() -> None:
    settings = make_settings()
    async with httpx.AsyncClient() as client:
        service = OpenMeteoService(client, settings)
        with respx.mock:
            respx.get("https://weather.test/v1/forecast").mock(
                return_value=httpx.Response(200, json=WEATHER_PAYLOAD)
            )
            weather = await service.get_weather(55.75, 37.61, UnitSystem.metric, 7)

    assert weather.timezone == "Europe/Moscow"
    assert weather.current.temperature_2m == -3.0
    assert weather.daily.temperature_2m_min == [-5.0]


async def test_api_key_is_forwarded_when_configured() -> None:
    settings = make_settings(open_meteo_api_key="secret")
    async with httpx.AsyncClient() as client:
        service = OpenMeteoService(client, settings)
        with respx.mock as mock:
            route = mock.get("https://weather.test/v1/forecast").mock(
                return_value=httpx.Response(200, json=WEATHER_PAYLOAD)
            )
            await service.get_weather(55.75, 37.61, UnitSystem.metric, 7)

    assert route.calls.last.request.url.params["apikey"] == "secret"


async def test_imperial_units_are_sent_to_upstream() -> None:
    settings = make_settings()
    async with httpx.AsyncClient() as client:
        service = OpenMeteoService(client, settings)
        with respx.mock as mock:
            route = mock.get("https://weather.test/v1/forecast").mock(
                return_value=httpx.Response(200, json=WEATHER_PAYLOAD)
            )
            await service.get_weather(55.75, 37.61, UnitSystem.imperial, 7)

    params = route.calls.last.request.url.params
    assert params["temperature_unit"] == "fahrenheit"
    assert params["wind_speed_unit"] == "mph"
    assert "apikey" not in params
