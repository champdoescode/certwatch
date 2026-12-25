"""Create the CertWatch FastAPI application."""

from fastapi import FastAPI

from certwatch.api.api_messages import API_TITLE
from certwatch.api.error_handlers import register_error_handlers
from certwatch.api.health import health_router
from certwatch.service_wiring import AppServices


def create_app(services: AppServices) -> FastAPI:
    app = FastAPI(title=API_TITLE)
    app.state.services = services
    register_error_handlers(app)
    app.include_router(health_router)
    return app
