"""Pydantic model for the health-check response."""

from pydantic import BaseModel


class HealthResponse(BaseModel):
    """Structured response returned by GET /health."""

    status: str
    service: str
    environment: str
    version: str
    timestamp: str
