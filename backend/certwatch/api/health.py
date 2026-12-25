"""Health route for the HTTP API."""

from fastapi import APIRouter

from certwatch.api.api_messages import HEALTH_PATH, HEALTH_STATUS_KEY, HEALTH_STATUS_OK

health_router = APIRouter()


@health_router.get(HEALTH_PATH)
def health() -> dict[str, str]:
    return {HEALTH_STATUS_KEY: HEALTH_STATUS_OK}
