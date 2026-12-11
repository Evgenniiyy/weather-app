"""OpenAI-compatible LLM client for the weather assistant."""

from __future__ import annotations

import json
import logging
import re
from typing import Any

import httpx
from pydantic import ValidationError

from app.core.config import Settings
from app.core.exceptions import AssistantNotConfiguredError, UpstreamServiceError
from app.schemas.assistant import AssistantRequest, AssistantResponse

logger = logging.getLogger(__name__)

_JSON_FENCE = re.compile(r"```(?:json)?\s*(.*?)```", re.DOTALL | re.IGNORECASE)

_SYSTEM_PROMPT = (
    "Ты — краткий помощник по погоде и одежде. Пиши по-русски, дружелюбно и без воды. "
    "Верни ТОЛЬКО JSON-объект такого вида: "
    '{"summary": "...", "clothing": ["...", "..."], "tips": ["..."]}. '
    "Правила: summary — 1–2 предложения о том, чего ждать от погоды сегодня; "
    "clothing — 3–5 коротких пунктов, как одеться (слои, обувь, аксессуары); "
    "tips — 1–3 практичных совета (зонт, ветер, гололёд, солнце). "
    "Учитывай ощущаемую температуру, ветер, влажность и вероятность осадков. "
    "Не добавляй markdown и любой текст вне JSON."
)


class LLMService:
    """Generate structured weather advice via an OpenAI-compatible API."""

    def __init__(self, client: httpx.AsyncClient, settings: Settings) -> None:
        self._client = client
        self._settings = settings

    async def advise(self, request: AssistantRequest) -> AssistantResponse:
        """Return clothing and outlook advice for the given weather summary."""
        self._ensure_configured()
        payload = self._build_payload(request)

        response = await self._post(payload)
        if response.status_code == 400 and "response_format" in payload:
            payload.pop("response_format", None)
            response = await self._post(payload)

        if response.status_code >= 400:
            logger.warning("LLM returned %s", response.status_code)
            raise UpstreamServiceError("llm", f"provider responded with {response.status_code}")

        try:
            data: Any = response.json()
        except ValueError as exc:
            raise UpstreamServiceError("llm", "invalid JSON from provider") from exc

        content = self._extract_content(data)
        return self._parse_advice(content)

    def _ensure_configured(self) -> None:
        if not (
            self._settings.llm_base_url and self._settings.llm_api_key and self._settings.llm_model
        ):
            raise AssistantNotConfiguredError

    async def _post(self, payload: dict[str, Any]) -> httpx.Response:
        url = f"{self._settings.llm_base_url.rstrip('/')}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self._settings.llm_api_key}",
            "Content-Type": "application/json",
        }
        try:
            return await self._client.post(
                url,
                json=payload,
                headers=headers,
                timeout=self._settings.llm_timeout,
            )
        except httpx.HTTPError as exc:
            logger.warning("LLM request failed: %s", exc)
            raise UpstreamServiceError("llm", "provider is unreachable") from exc

    def _build_payload(self, request: AssistantRequest) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "model": self._settings.llm_model,
            "messages": [
                {"role": "system", "content": _SYSTEM_PROMPT},
                {"role": "user", "content": self._format_weather(request)},
            ],
            "temperature": self._settings.llm_temperature,
            "max_tokens": self._settings.llm_max_tokens,
        }
        if self._settings.llm_json_mode:
            payload["response_format"] = {"type": "json_object"}
        return payload

    @staticmethod
    def _format_weather(request: AssistantRequest) -> str:
        current = request.current
        today = request.today
        temperature_unit = request.temperature_unit
        lines = [
            f"Локация: {request.location_name or 'не указана'}",
            f"Система единиц: {request.units.value}",
            "",
            "Сейчас:",
        ]

        if current.temperature is not None:
            lines.append(f"- Температура: {current.temperature:.1f} {temperature_unit}")
        if current.apparent_temperature is not None:
            lines.append(f"- Ощущается как: {current.apparent_temperature:.1f} {temperature_unit}")
        if current.relative_humidity is not None:
            lines.append(f"- Влажность: {current.relative_humidity}%")
        if current.wind_speed is not None:
            lines.append(f"- Ветер: {current.wind_speed:.1f} {request.wind_speed_unit}")
        if current.precipitation is not None:
            lines.append(f"- Осадки: {current.precipitation:.2f} {request.precipitation_unit}")
        if current.weather_description:
            lines.append(f"- Погода: {current.weather_description}")
        if current.is_day is not None:
            lines.append(f"- Время суток: {'день' if current.is_day else 'ночь'}")

        lines.extend(["", "Сегодня:"])
        if today.temperature_min is not None:
            lines.append(f"- Минимум: {today.temperature_min:.1f} {temperature_unit}")
        if today.temperature_max is not None:
            lines.append(f"- Максимум: {today.temperature_max:.1f} {temperature_unit}")
        if today.precipitation_probability_max is not None:
            lines.append(f"- Вероятность осадков: {today.precipitation_probability_max}%")
        if today.weather_description:
            lines.append(f"- Погода: {today.weather_description}")

        return "\n".join(lines)

    @staticmethod
    def _extract_content(data: Any) -> str:
        if not isinstance(data, dict):
            raise UpstreamServiceError("llm", "unexpected provider response")
        choices = data.get("choices")
        if not isinstance(choices, list) or not choices:
            raise UpstreamServiceError("llm", "provider returned no choices")

        first = choices[0]
        message = first.get("message") if isinstance(first, dict) else None
        content = message.get("content") if isinstance(message, dict) else None
        if isinstance(content, list):
            content = "".join(
                part.get("text", "")
                for part in content
                if isinstance(part, dict) and isinstance(part.get("text"), str)
            )
        if not isinstance(content, str) or not content.strip():
            raise UpstreamServiceError("llm", "provider returned empty content")
        return content

    @staticmethod
    def _parse_advice(content: str) -> AssistantResponse:
        match = _JSON_FENCE.search(content)
        if match:
            content = match.group(1)

        start = content.find("{")
        end = content.rfind("}")
        if start == -1 or end <= start:
            raise UpstreamServiceError("llm", "provider returned invalid advice")

        try:
            payload = json.loads(content[start : end + 1])
            return AssistantResponse.model_validate(payload)
        except (ValueError, ValidationError) as exc:
            raise UpstreamServiceError("llm", "provider returned invalid advice") from exc
