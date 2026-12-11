"""FastAPI application entrypoint."""

from __future__ import annotations

from contextlib import asynccontextmanager
from uuid import uuid4

import httpx
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app import __version__
from app.api.routes import assistant, geocoding, health, weather
from app.core.config import get_settings
from app.core.exceptions import AssistantNotConfiguredError, UpstreamServiceError
from app.core.logging import setup_logging


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage shared resources for the application lifetime."""
    settings = get_settings()
    setup_logging(settings.log_level)
    app.state.http_client = httpx.AsyncClient(timeout=settings.http_timeout)
    try:
        yield
    finally:
        await app.state.http_client.aclose()


settings = get_settings()

app = FastAPI(
    title="Weather API",
    description="Backend proxy for the Open-Meteo weather and geocoding APIs.",
    version=__version__,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


@app.middleware("http")
async def add_request_id(request: Request, call_next):
    """Propagate or generate a request id for tracing."""
    request_id = request.headers.get("X-Request-ID", uuid4().hex)
    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    return response


@app.exception_handler(UpstreamServiceError)
async def upstream_error_handler(_: Request, exc: UpstreamServiceError) -> JSONResponse:
    """Translate upstream failures into a clean 502 response."""
    return JSONResponse(
        status_code=502,
        content={
            "error": "upstream_error",
            "service": exc.service,
            "detail": exc.detail,
        },
    )


@app.exception_handler(AssistantNotConfiguredError)
async def assistant_not_configured_handler(
    _: Request, __: AssistantNotConfiguredError
) -> JSONResponse:
    """Tell the client that the LLM assistant needs configuration."""
    return JSONResponse(
        status_code=503,
        content={
            "error": "assistant_not_configured",
            "detail": "LLM assistant is not configured",
        },
    )


app.include_router(health.router, prefix="/api/v1")
app.include_router(geocoding.router, prefix="/api/v1")
app.include_router(weather.router, prefix="/api/v1")
app.include_router(assistant.router, prefix="/api/v1")
