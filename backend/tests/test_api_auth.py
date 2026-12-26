"""Checks for token login, expiry, and protected routes."""

from datetime import timedelta
from http import HTTPStatus

from fastapi.testclient import TestClient

from certwatch.api.api_messages import (
    ASSETS_PATH,
    AUTH_LOGIN_PATH,
    AUTH_LOGOUT_PATH,
    AUTH_ME_PATH,
    HEALTH_PATH,
)
from certwatch.api.app import create_app
from certwatch.domain.auth_errors import (
    INVALID_CREDENTIALS,
    LOGIN_REQUIRED,
    TOKEN_EXPIRED,
)
from certwatch.domain.roles import ROLE_ADMIN, ROLE_OWNER
from tests.api_fakes import api_client, app_services, login, seed_owner
from tests.asset_fakes import DEFAULT_OWNER_EMAIL, DEFAULT_OWNER_NAME, TEST_TODAY
from tests.auth_fakes import (
    TEST_ADMIN_EMAIL,
    TEST_ADMIN_PASSWORD,
    TEST_OWNER_PASSWORD,
)


def test_login_returns_a_bearer_token() -> None:
    client = TestClient(create_app(app_services()))

    response = client.post(
        AUTH_LOGIN_PATH,
        json={"email": TEST_ADMIN_EMAIL, "password": TEST_ADMIN_PASSWORD},
    )

    assert response.status_code == HTTPStatus.OK
    assert response.json()["token_type"] == "bearer"
    assert response.json()["account"]["role"] == ROLE_ADMIN
    assert response.json()["token"] != ""


def test_login_rejects_a_wrong_password() -> None:
    client = TestClient(create_app(app_services()))

    response = client.post(
        AUTH_LOGIN_PATH,
        json={"email": TEST_ADMIN_EMAIL, "password": "wrong-password"},
    )

    assert response.status_code == HTTPStatus.UNAUTHORIZED
    assert response.json()["detail"] == INVALID_CREDENTIALS


def test_me_returns_the_signed_in_account() -> None:
    client = api_client()

    response = client.get(AUTH_ME_PATH)

    assert response.status_code == HTTPStatus.OK
    assert response.json()["email"] == TEST_ADMIN_EMAIL


def test_assets_require_a_login_token() -> None:
    client = TestClient(create_app(app_services()))

    response = client.get(ASSETS_PATH)

    assert response.status_code == HTTPStatus.UNAUTHORIZED
    assert response.json()["detail"] == LOGIN_REQUIRED


def test_health_stays_public() -> None:
    client = TestClient(create_app(app_services()))

    response = client.get(HEALTH_PATH)

    assert response.status_code == HTTPStatus.OK


def test_logout_revokes_the_login_token() -> None:
    client = api_client()

    client.post(AUTH_LOGOUT_PATH)
    response = client.get(AUTH_ME_PATH)

    assert response.status_code == HTTPStatus.UNAUTHORIZED
    assert response.json()["detail"] == LOGIN_REQUIRED


def test_owner_can_log_in_with_email_and_password() -> None:
    client = api_client()
    seed_owner(client, DEFAULT_OWNER_NAME, DEFAULT_OWNER_EMAIL)
    owner_client = TestClient(client.app)

    token = login(owner_client, DEFAULT_OWNER_EMAIL, TEST_OWNER_PASSWORD)
    response = owner_client.get(AUTH_ME_PATH)

    assert token != ""
    assert response.json()["role"] == ROLE_OWNER
    assert response.json()["email"] == DEFAULT_OWNER_EMAIL


def test_expired_token_cannot_read_the_current_account() -> None:
    services = app_services()
    issued = services.auth.login(TEST_ADMIN_EMAIL, TEST_ADMIN_PASSWORD)
    services.auth._clock._today = TEST_TODAY + timedelta(days=1)
    client = TestClient(create_app(services))
    client.headers["Authorization"] = f"Bearer {issued.token}"

    response = client.get(AUTH_ME_PATH)

    assert response.status_code == HTTPStatus.UNAUTHORIZED
    assert response.json()["detail"] == TOKEN_EXPIRED
