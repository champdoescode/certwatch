"""Checks for owner reassignment HTTP route."""

from dataclasses import asdict
from http import HTTPStatus

from fastapi.testclient import TestClient

from certwatch.api.api_messages import ASSET_OWNER_PATH, ASSETS_PATH, OWNERS_PATH
from certwatch.domain.asset_errors import AssetNotFoundError
from certwatch.domain.owner_errors import OwnerNotFoundError
from tests.api_fakes import api_client
from tests.asset_builders import valid_new_asset
from tests.asset_fakes import DEFAULT_OWNER_EMAIL, DEFAULT_OWNER_NAME

FIRST_ASSET_ID = 1
SECOND_OWNER_ID = 2
MISSING_ASSET_ID = 9
MISSING_OWNER_ID = 7
SECOND_OWNER_NAME = "Bob Security"
SECOND_OWNER_EMAIL = "bob@example.com"


def test_reassign_owner_returns_the_classified_asset_view() -> None:
    client = _client_with_two_owners_and_asset()

    response = client.put(
        _owner_path(FIRST_ASSET_ID),
        json={"owner_id": SECOND_OWNER_ID},
    )

    assert response.status_code == HTTPStatus.OK
    assert response.json()["owner_id"] == SECOND_OWNER_ID
    assert response.json()["owner_name"] == SECOND_OWNER_NAME


def test_reassign_owner_returns_not_found_for_a_missing_asset() -> None:
    client = _client_with_two_owners_and_asset()

    response = client.put(
        _owner_path(MISSING_ASSET_ID),
        json={"owner_id": SECOND_OWNER_ID},
    )

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert response.json()["detail"] == str(
        AssetNotFoundError(MISSING_ASSET_ID)
    )


def test_reassign_owner_returns_not_found_for_a_missing_owner() -> None:
    client = _client_with_two_owners_and_asset()

    response = client.put(
        _owner_path(FIRST_ASSET_ID),
        json={"owner_id": MISSING_OWNER_ID},
    )

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert response.json()["detail"] == str(
        OwnerNotFoundError(MISSING_OWNER_ID)
    )


def _client_with_two_owners_and_asset() -> TestClient:
    client = api_client()
    client.post(
        OWNERS_PATH,
        json={"name": DEFAULT_OWNER_NAME, "email": DEFAULT_OWNER_EMAIL},
    )
    client.post(
        OWNERS_PATH,
        json={"name": SECOND_OWNER_NAME, "email": SECOND_OWNER_EMAIL},
    )
    client.post(ASSETS_PATH, json=asdict(valid_new_asset()))
    return client


def _owner_path(asset_id: int) -> str:
    return ASSET_OWNER_PATH.format(asset_id=asset_id)
