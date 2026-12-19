"""Application entry point for the WarmthLoop API."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.routes.health import router as health_router
from app.routes.items import router as items_router
from app.routes.reservations import router as reservations_router


def create_app() -> FastAPI:
    """Build and configure the FastAPI application instance."""
    settings = get_settings()

    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description="Backend API for WarmthLoop - Campus Winter Essentials Exchange.",
    )

    # Allow the React dev server (running on a different port) to call this API.
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Register API routers.
    app.include_router(health_router)
    app.include_router(items_router)
    app.include_router(reservations_router)

    return app


app = create_app()
