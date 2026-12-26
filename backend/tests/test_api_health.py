"""Checks for the HTTP API health route."""

from http import HTTPStatus

from fastapi.testclient import TestClient

from certwatch.api.api_messages import (
    HEALTH_PATH,
    HEALTH_STATUS_KEY,
    HEALTH_STATUS_OK,
)
from certwatch.api.app import create_app
from tests.api_fakes import app_services


def test_health_returns_ok() -> None:
    client = TestClient(create_app(app_services()))

    response = client.get(HEALTH_PATH)

    assert response.status_code == HTTPStatus.OK
    assert response.json() == {HEALTH_STATUS_KEY: HEALTH_STATUS_OK}
