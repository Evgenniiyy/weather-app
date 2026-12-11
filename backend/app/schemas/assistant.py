"""Schemas for the AI weather assistant."""

from pydantic import BaseModel, Field

from app.schemas.weather import UnitSystem


class AssistantCurrent(BaseModel):
    """Current conditions passed to the assistant."""

    temperature: float | None = None
    apparent_temperature: float | None = None
    relative_humidity: int | None = None
    precipitation: float | None = None
    weather_code: int | None = None
    weather_description: str = Field(default="", max_length=120)
    wind_speed: float | None = None
    is_day: int | None = None


class AssistantToday(BaseModel):
    """Today's summary passed to the assistant."""

    temperature_max: float | None = None
    temperature_min: float | None = None
    precipitation_probability_max: int | None = None
    weather_code: int | None = None
    weather_description: str = Field(default="", max_length=120)


class AssistantRequest(BaseModel):
    """Weather summary sent by the frontend to generate advice."""

    location_name: str = Field(default="", max_length=160)
    units: UnitSystem = UnitSystem.metric
    temperature_unit: str = Field(default="°C", max_length=16)
    wind_speed_unit: str = Field(default="км/ч", max_length=16)
    precipitation_unit: str = Field(default="мм", max_length=16)
    current: AssistantCurrent
    today: AssistantToday


class AssistantResponse(BaseModel):
    """Structured clothing and outlook advice."""

    summary: str = Field(min_length=1, max_length=600)
    clothing: list[str] = Field(min_length=1, max_length=8)
    tips: list[str] = Field(default_factory=list, max_length=6)
