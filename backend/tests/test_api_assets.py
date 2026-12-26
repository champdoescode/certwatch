"""Checks for asset HTTP routes."""

from dataclasses import asdict
from datetime import date
from http import HTTPStatus

from fastapi.testclient import TestClient

from certwatch.api.api_messages import ASSET_PATH, ASSETS_PATH, OWNERS_PATH
from certwatch.domain.asset_errors import AssetNotFoundError
from certwatch.domain.asset_values import (
    ASSET_TYPE_API_TOKEN,
    ENVIRONMENT_QA,
    EXPIRY_STATUS_OK,
    LIFECYCLE_STATUS_ACTIVE,
)
from certwatch.domain.owner_errors import OwnerNotFoundError
from certwatch.services.asset_messages import EMPTY_ASSET_NAME
from tests.api_fakes import api_client
from tests.asset_builders import (
    DEFAULT_ASSET_NAME,
    DEFAULT_EXPIRY_DATE,
    valid_asset_update,
    valid_new_asset,
)
from tests.asset_fakes import (
    DEFAULT_OWNER_EMAIL,
    DEFAULT_OWNER_NAME,
    TEST_TODAY,
)

FIRST_ASSET_ID = 1
MISSING_ASSET_ID = 9
MISSING_OWNER_ID = 7
UPDATED_ASSET_NAME = "staging.internal TLS"


def test_add_asset_returns_the_classified_asset_view() -> None:
    client = _client_with_owner()

    response = client.post(ASSETS_PATH, json=asdict(valid_new_asset()))

    assert response.status_code == HTTPStatus.CREATED
    assert response.json()["id"] == FIRST_ASSET_ID
    assert response.json()["name"] == DEFAULT_ASSET_NAME
    assert response.json()["owner_name"] == DEFAULT_OWNER_NAME
    assert response.json()["status"] == LIFECYCLE_STATUS_ACTIVE
    assert response.json()["expiry_status"] == EXPIRY_STATUS_OK
    assert response.json()["days_until_expiry"] == _days_until(
        DEFAULT_EXPIRY_DATE
    )


def test_add_asset_rejects_an_empty_name() -> None:
    client = _client_with_owner()

    response = client.post(
        ASSETS_PATH, json=asdict(valid_new_asset(name="   "))
    )

    assert response.status_code == HTTPStatus.BAD_REQUEST
    assert response.json()["detail"] == EMPTY_ASSET_NAME


def test_add_asset_returns_not_found_for_a_missing_owner() -> None:
    client = api_client()

    response = client.post(
        ASSETS_PATH, json=asdict(valid_new_asset(owner_id=MISSING_OWNER_ID))
    )

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert response.json()["detail"] == str(
        OwnerNotFoundError(MISSING_OWNER_ID)
    )


def test_list_assets_returns_an_empty_list() -> None:
    client = api_client()

    response = client.get(ASSETS_PATH)

    assert response.status_code == HTTPStatus.OK
    assert response.json() == []


def test_list_assets_includes_owner_name() -> None:
    client = _client_with_owner()
    client.post(ASSETS_PATH, json=asdict(valid_new_asset()))

    response = client.get(ASSETS_PATH)

    assert response.json()[0]["owner_name"] == DEFAULT_OWNER_NAME


def test_view_asset_returns_the_classified_asset_view() -> None:
    client = _client_with_owner()
    client.post(ASSETS_PATH, json=asdict(valid_new_asset()))

    response = client.get(_asset_path(FIRST_ASSET_ID))

    assert response.status_code == HTTPStatus.OK
    assert response.json()["name"] == DEFAULT_ASSET_NAME
    assert response.json()["owner_name"] == DEFAULT_OWNER_NAME
    assert response.json()["expiry_status"] == EXPIRY_STATUS_OK


def test_view_asset_returns_not_found_for_a_missing_asset() -> None:
    client = api_client()

    response = client.get(_asset_path(MISSING_ASSET_ID))

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert response.json()["detail"] == str(
        AssetNotFoundError(MISSING_ASSET_ID)
    )


def test_update_asset_returns_the_classified_asset_view() -> None:
    client = _client_with_owner()
    client.post(ASSETS_PATH, json=asdict(valid_new_asset()))

    response = client.put(
        _asset_path(FIRST_ASSET_ID),
        json=asdict(
            valid_asset_update(
                name=UPDATED_ASSET_NAME,
                asset_type=ASSET_TYPE_API_TOKEN,
                environment=ENVIRONMENT_QA,
            )
        ),
    )

    assert response.status_code == HTTPStatus.OK
    assert response.json()["name"] == UPDATED_ASSET_NAME
    assert response.json()["asset_type"] == ASSET_TYPE_API_TOKEN
    assert response.json()["environment"] == ENVIRONMENT_QA
    assert response.json()["owner_name"] == DEFAULT_OWNER_NAME
    assert response.json()["expiry_status"] == EXPIRY_STATUS_OK


def test_update_asset_returns_not_found_for_a_missing_asset() -> None:
    client = _client_with_owner()

    response = client.put(
        _asset_path(MISSING_ASSET_ID),
        json=asdict(valid_asset_update()),
    )

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert response.json()["detail"] == str(
        AssetNotFoundError(MISSING_ASSET_ID)
    )


def _client_with_owner() -> TestClient:
    client = api_client()
    client.post(
        OWNERS_PATH,
        json={"name": DEFAULT_OWNER_NAME, "email": DEFAULT_OWNER_EMAIL},
    )
    return client


def _asset_path(asset_id: int) -> str:
    return ASSET_PATH.format(asset_id=asset_id)


def _days_until(expiry_date: str) -> int:
    return (date.fromisoformat(expiry_date) - TEST_TODAY).days
