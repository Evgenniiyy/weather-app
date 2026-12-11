"""Unit tests for the LLM service (mocked HTTP)."""

import json

import httpx
import pytest
import respx

from app.core.config import Settings
from app.core.exceptions import AssistantNotConfiguredError, UpstreamServiceError
from app.schemas.assistant import AssistantRequest
from app.services.llm import LLMService

LLM_URL = "https://llm.test/v1/chat/completions"

ADVICE = {
    "summary": "Сегодня холодно и снежно.",
    "clothing": ["Тёплая куртка", "Шапка и перчатки", "Зимняя обувь"],
    "tips": ["Возьмите зонт", "Осторожно на дорогах"],
}

CHAT_RESPONSE = {
    "choices": [
        {
            "message": {
                "content": json.dumps(ADVICE, ensure_ascii=False),
            }
        }
    ]
}


def make_settings(**overrides) -> Settings:
    defaults = {
        "llm_base_url": "https://llm.test/v1",
        "llm_api_key": "secret",
        "llm_model": "test-model",
        "llm_json_mode": True,
    }
    defaults.update(overrides)
    return Settings(**defaults)


def make_request() -> AssistantRequest:
    return AssistantRequest.model_validate(
        {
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
    )


async def test_advise_returns_structured_response() -> None:
    settings = make_settings()
    async with httpx.AsyncClient() as client:
        service = LLMService(client, settings)
        with respx.mock(assert_all_called=True) as mock:
            route = mock.post(LLM_URL).mock(return_value=httpx.Response(200, json=CHAT_RESPONSE))
            advice = await service.advise(make_request())

    assert advice.summary == ADVICE["summary"]
    assert advice.clothing == ADVICE["clothing"]
    request = route.calls.last.request
    assert request.headers["Authorization"] == "Bearer secret"
    body = json.loads(request.content)
    assert body["model"] == "test-model"
    assert body["response_format"] == {"type": "json_object"}
    assert "-3.0 °C" in body["messages"][1]["content"]


async def test_advise_extracts_json_from_code_fence() -> None:
    settings = make_settings()
    fenced = {
        "choices": [
            {
                "message": {
                    "content": f"```json\n{json.dumps(ADVICE, ensure_ascii=False)}\n```",
                }
            }
        ]
    }
    async with httpx.AsyncClient() as client:
        service = LLMService(client, settings)
        with respx.mock:
            respx.post(LLM_URL).mock(return_value=httpx.Response(200, json=fenced))
            advice = await service.advise(make_request())

    assert advice.tips == ADVICE["tips"]


async def test_advise_retries_without_json_mode_on_400() -> None:
    settings = make_settings()
    async with httpx.AsyncClient() as client:
        service = LLMService(client, settings)
        with respx.mock(assert_all_called=True) as mock:
            route = mock.post(LLM_URL).mock(
                side_effect=[
                    httpx.Response(400, json={"error": "response_format unsupported"}),
                    httpx.Response(200, json=CHAT_RESPONSE),
                ]
            )
            advice = await service.advise(make_request())

    assert advice.summary == ADVICE["summary"]
    assert "response_format" in json.loads(route.calls[0].request.content)
    assert "response_format" not in json.loads(route.calls[1].request.content)


async def test_advise_raises_when_not_configured() -> None:
    settings = make_settings(llm_api_key="")
    async with httpx.AsyncClient() as client:
        service = LLMService(client, settings)
        with pytest.raises(AssistantNotConfiguredError):
            await service.advise(make_request())


async def test_advise_raises_on_provider_error() -> None:
    settings = make_settings()
    async with httpx.AsyncClient() as client:
        service = LLMService(client, settings)
        with respx.mock:
            respx.post(LLM_URL).mock(return_value=httpx.Response(500, json={}))
            with pytest.raises(UpstreamServiceError):
                await service.advise(make_request())


async def test_advise_raises_on_invalid_advice() -> None:
    settings = make_settings()
    invalid = {"choices": [{"message": {"content": "не JSON"}}]}
    async with httpx.AsyncClient() as client:
        service = LLMService(client, settings)
        with respx.mock:
            respx.post(LLM_URL).mock(return_value=httpx.Response(200, json=invalid))
            with pytest.raises(UpstreamServiceError):
                await service.advise(make_request())


async def test_advise_raises_on_network_error() -> None:
    settings = make_settings()
    async with httpx.AsyncClient() as client:
        service = LLMService(client, settings)
        with respx.mock:
            respx.post(LLM_URL).mock(side_effect=httpx.ConnectError("boom"))
            with pytest.raises(UpstreamServiceError):
                await service.advise(make_request())
