"""Health check schemas."""

from pydantic import BaseModel


class HealthResponse(BaseModel):
    """Basic service liveness information."""

    status: str
    environment: str
    version: str
