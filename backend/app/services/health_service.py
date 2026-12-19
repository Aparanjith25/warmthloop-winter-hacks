"""Business logic for service health checks."""

from datetime import datetime, timezone

from app.core.config import get_settings
from app.models.health import HealthResponse


def get_health_status() -> HealthResponse:
    """Build the current health status payload for the API."""
    settings = get_settings()

    return HealthResponse(
        status="ok",
        service=settings.app_name,
        environment=settings.app_env,
        version=settings.app_version,
        timestamp=datetime.now(timezone.utc).isoformat(),
    )
