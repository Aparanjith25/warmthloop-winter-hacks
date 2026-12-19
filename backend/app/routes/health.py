"""Health-check route for local verification and cloud monitoring."""

from fastapi import APIRouter

from app.models.health import HealthResponse
from app.services.health_service import get_health_status

router = APIRouter(tags=["Health"])


@router.get("/health", response_model=HealthResponse, summary="Check API health")
def read_health() -> HealthResponse:
    """Return a simple status payload confirming the backend is running."""
    return get_health_status()
