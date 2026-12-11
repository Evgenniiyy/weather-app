"""Assistant endpoint tests."""

from httpx import AsyncClient

from app.api.deps import get_llm_service
from app.core.exceptions import AssistantNotConfiguredError, UpstreamServiceError
from app.main import app
from app.schemas.assistant import AssistantRequest, AssistantResponse

PAYLOAD = {
    "location_name": "Москва, Россия",
    "units": "metric",
    "temperature_unit": "°C",
    "wind_speed_unit": "км/ч",
    "precipitation_unit": "мм",
    "current": {
        "temperature": -3.0,
        "apparent_temperature": -7.0,
        "relative_humidity": 80,
        "precipitation": 0.0,
        "weather_code": 71,
        "weather_description": "Небольшой снег",
        "wind_speed": 12.0,
        "is_day": 1,
    },
    "today": {
        "temperature_max": -1.0,
        "temperature_min": -5.0,
        "precipitation_probability_max": 20,
        "weather_code": 71,
        "weather_description": "Небольшой снег",
    },
}

ADVICE = {
    "summary": "Сегодня холодно и снежно.",
    "clothing": ["Тёплая куртка", "Шапка и перчатки", "Зимняя обувь"],
    "tips": ["Возьмите зонт", "Осторожно на дорогах"],
}


class FakeLLMService:
    def __init__(self) -> None:
        self.last_request: AssistantRequest | None = None

    async def advise(self, request: AssistantRequest) -> AssistantResponse:
        self.last_request = request
        return AssistantResponse.model_validate(ADVICE)


class NotConfiguredLLMService:
    async def advise(self, request: AssistantRequest) -> AssistantResponse:
        raise AssistantNotConfiguredError


class FailingLLMService:
    async def advise(self, request: AssistantRequest) -> AssistantResponse:
        raise UpstreamServiceError("llm", "provider is unreachable")


async def test_assistant_returns_advice(client: AsyncClient) -> None:
    service = FakeLLMService()
    app.dependency_overrides[get_llm_service] = lambda: service

    response = await client.post("/api/v1/assistant", json=PAYLOAD)

    assert response.status_code == 200
    body = response.json()
    assert body["summary"] == ADVICE["summary"]
    assert body["clothing"] == ADVICE["clothing"]
    assert service.last_request is not None
    assert service.last_request.location_name == "Москва, Россия"


async def test_assistant_requires_valid_payload(client: AsyncClient) -> None:
    response = await client.post("/api/v1/assistant", json={"location_name": "Москва"})

    assert response.status_code == 422


async def test_assistant_returns_503_without_configuration(client: AsyncClient) -> None:
    app.dependency_overrides[get_llm_service] = lambda: NotConfiguredLLMService()

    response = await client.post("/api/v1/assistant", json=PAYLOAD)

    assert response.status_code == 503
    assert response.json()["error"] == "assistant_not_configured"


async def test_assistant_maps_llm_error_to_502(client: AsyncClient) -> None:
    app.dependency_overrides[get_llm_service] = lambda: FailingLLMService()

    response = await client.post("/api/v1/assistant", json=PAYLOAD)

    assert response.status_code == 502
    assert response.json()["error"] == "upstream_error"
