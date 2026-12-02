"""Schemas for the weather forecast endpoint."""

from enum import StrEnum

from pydantic import BaseModel, Field


class UnitSystem(StrEnum):
    """Supported unit systems."""

    metric = "metric"
    imperial = "imperial"


class CurrentWeather(BaseModel):
    """Current conditions at the requested location."""

    time: str
    temperature_2m: float | None = None
    apparent_temperature: float | None = None
    relative_humidity_2m: int | None = None
    precipitation: float | None = None
    weather_code: int | None = None
    wind_speed_10m: float | None = None
    is_day: int | None = None


class HourlyWeather(BaseModel):
    """Hourly series (aligned by index with ``time``)."""

    time: list[str]
    temperature_2m: list[float | None] = Field(default_factory=list)
    precipitation_probability: list[int | None] = Field(default_factory=list)
    weather_code: list[int | None] = Field(default_factory=list)


class DailyWeather(BaseModel):
    """Daily series (aligned by index with ``time``)."""

    time: list[str]
    weather_code: list[int | None] = Field(default_factory=list)
    temperature_2m_max: list[float | None] = Field(default_factory=list)
    temperature_2m_min: list[float | None] = Field(default_factory=list)
    precipitation_probability_max: list[int | None] = Field(default_factory=list)
    sunrise: list[str] = Field(default_factory=list)
    sunset: list[str] = Field(default_factory=list)


class WeatherResponse(BaseModel):
    """Normalized forecast response returned by our API."""

    latitude: float
    longitude: float
    timezone: str
    timezone_abbreviation: str
    elevation: float | None = None
    current: CurrentWeather
    current_units: dict[str, str] = Field(default_factory=dict)
    hourly: HourlyWeather
    hourly_units: dict[str, str] = Field(default_factory=dict)
    daily: DailyWeather
    daily_units: dict[str, str] = Field(default_factory=dict)
