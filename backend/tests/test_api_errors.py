"""Checks for HTTP mapping of CertWatch errors."""

from collections.abc import Callable
from http import HTTPStatus

from fastapi import FastAPI
from fastapi.testclient import TestClient
from httpx2 import Response

from certwatch.api.api_messages import ERROR_DETAIL_KEY
from certwatch.api.app import create_app
from certwatch.config.settings import MissingSettingsError
from certwatch.db.connection import DatabaseConnectionError
from certwatch.domain.asset_errors import AssetNotFoundError, AssetValidationError
from certwatch.domain.demo_seed_errors import DemoSeedError
from certwatch.domain.owner_errors import (
    DuplicateOwnerEmailError,
    OwnerNotFoundError,
    OwnerValidationError,
)
from certwatch.domain.renewal_errors import RenewalValidationError
from certwatch.errors import CertWatchError
from certwatch.services.asset_messages import EMPTY_ASSET_NAME
from certwatch.services.owner_service import EMPTY_OWNER_NAME
from certwatch.services.renewal_messages import NEW_EXPIRY_MUST_BE_LATER
from tests.api_fakes import app_services

ERROR_PROBE_PATH = "/error-probe"
MISSING_OWNER_ID = 9
MISSING_ASSET_ID = 4
DUPLICATE_OWNER_EMAIL = "alice@example.com"
DATABASE_UNAVAILABLE = "Could not connect to PostgreSQL."
MISSING_SETTINGS = "Missing required environment variables: DB_HOST."
DEMO_SEED_FAILURE = "Demo owner email is missing: alice@example.com"
UNEXPECTED_FAILURE = "Could not list assets."
HTTP_BAD_REQUEST = HTTPStatus.BAD_REQUEST
HTTP_NOT_FOUND = HTTPStatus.NOT_FOUND
HTTP_CONFLICT = HTTPStatus.CONFLICT
HTTP_INTERNAL_ERROR = HTTPStatus.INTERNAL_SERVER_ERROR
HTTP_SERVICE_UNAVAILABLE = HTTPStatus.SERVICE_UNAVAILABLE


def test_missing_owner_returns_not_found() -> None:
    error = OwnerNotFoundError(MISSING_OWNER_ID)

    response = _response_for(error)

    _assert_error_response(response, HTTP_NOT_FOUND, str(error))


def test_missing_asset_returns_not_found() -> None:
    error = AssetNotFoundError(MISSING_ASSET_ID)

    response = _response_for(error)

    _assert_error_response(response, HTTP_NOT_FOUND, str(error))


def test_owner_validation_returns_bad_request() -> None:
    error = OwnerValidationError(EMPTY_OWNER_NAME)

    response = _response_for(error)

    _assert_error_response(response, HTTP_BAD_REQUEST, EMPTY_OWNER_NAME)


def test_asset_validation_returns_bad_request() -> None:
    error = AssetValidationError(EMPTY_ASSET_NAME)

    response = _response_for(error)

    _assert_error_response(response, HTTP_BAD_REQUEST, EMPTY_ASSET_NAME)


def test_renewal_validation_returns_bad_request() -> None:
    error = RenewalValidationError(NEW_EXPIRY_MUST_BE_LATER)

    response = _response_for(error)

    _assert_error_response(response, HTTP_BAD_REQUEST, NEW_EXPIRY_MUST_BE_LATER)


def test_duplicate_owner_email_returns_conflict() -> None:
    error = DuplicateOwnerEmailError(DUPLICATE_OWNER_EMAIL)

    response = _response_for(error)

    _assert_error_response(response, HTTP_CONFLICT, str(error))


def test_database_connection_error_returns_service_unavailable() -> None:
    error = DatabaseConnectionError(DATABASE_UNAVAILABLE)

    response = _response_for(error)

    _assert_error_response(response, HTTP_SERVICE_UNAVAILABLE, DATABASE_UNAVAILABLE)


def test_missing_settings_returns_internal_error() -> None:
    error = MissingSettingsError(MISSING_SETTINGS)

    response = _response_for(error)

    _assert_error_response(response, HTTP_INTERNAL_ERROR, MISSING_SETTINGS)


def test_demo_seed_error_returns_internal_error() -> None:
    error = DemoSeedError(DEMO_SEED_FAILURE)

    response = _response_for(error)

    _assert_error_response(response, HTTP_INTERNAL_ERROR, DEMO_SEED_FAILURE)


def test_unlisted_certwatch_error_returns_internal_error() -> None:
    error = CertWatchError(UNEXPECTED_FAILURE)

    response = _response_for(error)

    _assert_error_response(response, HTTP_INTERNAL_ERROR, UNEXPECTED_FAILURE)


def _response_for(error: CertWatchError) -> Response:
    client = TestClient(_app_raising(error))
    return client.get(ERROR_PROBE_PATH)


def _app_raising(error: CertWatchError) -> FastAPI:
    app = create_app(app_services())
    app.add_api_route(ERROR_PROBE_PATH, _raiser(error), methods=["GET"])
    return app


def _raiser(error: CertWatchError) -> Callable[[], None]:
    def raise_error() -> None:
        raise error

    return raise_error


def _assert_error_response(
    response: Response, status_code: int, detail: str
) -> None:
    assert response.status_code == status_code
    assert response.json() == {ERROR_DETAIL_KEY: detail}
