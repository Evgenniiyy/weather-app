"""Geocoding endpoint tests."""

from httpx import AsyncClient

from app.api.deps import get_service
from app.main import app
from app.schemas.geocoding import GeoLocation


class FakeGeocodingService:
    async def geocode(self, name: str, count: int, language: str) -> list[GeoLocation]:
        return [
            GeoLocation(
                id=1,
                name="Москва",
                latitude=55.75,
                longitude=37.61,
                country="Россия",
                admin1="Москва",
                timezone="Europe/Moscow",
            )
        ]

    async def reverse_geocode(self, latitude: float, longitude: float) -> GeoLocation:
        return GeoLocation(
            id=2,
            name="Казань",
            latitude=latitude,
            longitude=longitude,
            country="Россия",
            admin1="Татарстан",
            timezone=None,
        )


async def test_geocode_returns_results(client: AsyncClient) -> None:
    app.dependency_overrides[get_service] = lambda: FakeGeocodingService()

    response = await client.get("/api/v1/geocode", params={"name": "Москва"})

    assert response.status_code == 200
    results = response.json()["results"]
    assert len(results) == 1
    assert results[0]["name"] == "Москва"
    assert results[0]["timezone"] == "Europe/Moscow"


async def test_geocode_rejects_too_short_query(client: AsyncClient) -> None:
    response = await client.get("/api/v1/geocode", params={"name": "M"})

    assert response.status_code == 422


async def test_reverse_geocode_returns_location(client: AsyncClient) -> None:
    app.dependency_overrides[get_service] = lambda: FakeGeocodingService()

    response = await client.get(
        "/api/v1/reverse-geocode", params={"latitude": 55.79, "longitude": 49.12}
    )

    assert response.status_code == 200
    body = response.json()
    assert body["name"] == "Казань"
    assert body["country"] == "Россия"


async def test_reverse_geocode_rejects_invalid_coordinates(client: AsyncClient) -> None:
    response = await client.get(
        "/api/v1/reverse-geocode", params={"latitude": 200, "longitude": 49.12}
    )

    assert response.status_code == 422
