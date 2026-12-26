"""Create the CertWatch FastAPI application."""

from fastapi import FastAPI

from certwatch.api.api_messages import API_TITLE
from certwatch.api.asset_routes import asset_router
from certwatch.api.auth_routes import auth_router
from certwatch.api.demo_seed_routes import demo_seed_router
from certwatch.api.error_handlers import register_error_handlers
from certwatch.api.expiry_routes import expiry_router
from certwatch.api.health import health_router
from certwatch.api.owner_routes import owner_router
from certwatch.api.project_routes import project_router
from certwatch.api.renewal_routes import renewal_router
from certwatch.api.report_routes import report_router
from certwatch.service_wiring import AppServices


def create_app(services: AppServices) -> FastAPI:
    app = FastAPI(title=API_TITLE)
    app.state.services = services
    register_error_handlers(app)
    app.include_router(health_router)
    app.include_router(auth_router)
    app.include_router(owner_router)
    app.include_router(project_router)
    app.include_router(expiry_router)
    app.include_router(asset_router)
    app.include_router(renewal_router)
    app.include_router(report_router)
    app.include_router(demo_seed_router)
    return app
