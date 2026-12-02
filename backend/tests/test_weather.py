"""Weather endpoint tests."""

from httpx import AsyncClient

from app.api.deps import get_service
from app.core.exceptions import UpstreamServiceError
from app.main import app
from app.schemas.weather import (
    CurrentWeather,
    DailyWeather,
    HourlyWeather,
    UnitSystem,
    WeatherResponse,
)


def build_weather() -> WeatherResponse:
    return WeatherResponse(
        latitude=55.75,
        longitude=37.61,
        timezone="Europe/Moscow",
        timezone_abbreviation="MSK",
        elevation=150.0,
        current=CurrentWeather(
            time="2026-12-02T12:00",
            temperature_2m=-3.0,
            apparent_temperature=-7.0,
            relative_humidity_2m=80,
            precipitation=0.0,
            weather_code=71,
            wind_speed_10m=12.0,
            is_day=1,
        ),
        current_units={
            "temperature_2m": "°C",
            "apparent_temperature": "°C",
            "relative_humidity_2m": "%",
            "precipitation": "мм",
            "wind_speed_10m": "км/ч",
        },
        hourly=HourlyWeather(
            time=["2026-12-02T12:00", "2026-12-02T13:00"],
            temperature_2m=[-3.0, -2.0],
            precipitation_probability=[10, 20],
            weather_code=[71, 71],
        ),
        hourly_units={"temperature_2m": "°C"},
        daily=DailyWeather(
            time=["2026-12-02"],
            weather_code=[71],
            temperature_2m_max=[-1.0],
            temperature_2m_min=[-5.0],
            precipitation_probability_max=[20],
            sunrise=["2026-12-02T08:30"],
            sunset=["2026-12-02T16:00"],
        ),
        daily_units={"temperature_2m_max": "°C"},
    )


class FakeWeatherService:
    def __init__(self) -> None:
        self.last_units: UnitSystem | None = None

    async def get_weather(
        self, latitude: float, longitude: float, units: UnitSystem, forecast_days: int
    ) -> WeatherResponse:
        self.last_units = units
        return build_weather()


class FailingWeatherService:
    async def get_weather(self, **_kwargs) -> WeatherResponse:
        raise UpstreamServiceError("open-meteo", "upstream is unreachable")


async def test_weather_returns_forecast(client: AsyncClient) -> None:
    service = FakeWeatherService()
    app.dependency_overrides[get_service] = lambda: service

    response = await client.get("/api/v1/weather", params={"latitude": 55.75, "longitude": 37.61})

    assert response.status_code == 200
    body = response.json()
    assert body["current"]["temperature_2m"] == -3.0
    assert body["daily"]["temperature_2m_min"] == [-5.0]
    assert service.last_units is UnitSystem.metric


async def test_weather_passes_imperial_units(client: AsyncClient) -> None:
    service = FakeWeatherService()
    app.dependency_overrides[get_service] = lambda: service

    response = await client.get(
        "/api/v1/weather",
        params={"latitude": 55.75, "longitude": 37.61, "units": "imperial"},
    )

    assert response.status_code == 200
    assert service.last_units is UnitSystem.imperial


async def test_weather_rejects_invalid_latitude(client: AsyncClient) -> None:
    response = await client.get("/api/v1/weather", params={"latitude": 100, "longitude": 37.61})

    assert response.status_code == 422


async def test_weather_maps_upstream_error_to_502(client: AsyncClient) -> None:
    app.dependency_overrides[get_service] = lambda: FailingWeatherService()

    response = await client.get("/api/v1/weather", params={"latitude": 55.75, "longitude": 37.61})

    assert response.status_code == 502
    assert response.json()["error"] == "upstream_error"
