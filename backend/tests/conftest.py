"""Shared test fixtures."""

import httpx
import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app


@pytest.fixture
async def client():
    """In-process HTTP client bound to the ASGI app (no network, no lifespan)."""
    transport = ASGITransport(app=app)
    # Validation-error paths still resolve dependencies, so provide the shared client.
    app.state.http_client = httpx.AsyncClient()
    try:
        async with AsyncClient(transport=transport, base_url="http://test") as async_client:
            yield async_client
    finally:
        await app.state.http_client.aclose()
        app.dependency_overrides.clear()
