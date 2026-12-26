"""Checks for due-soon and overdue HTTP routes."""

from dataclasses import asdict
from http import HTTPStatus

from fastapi.testclient import TestClient

from certwatch.api.api_messages import (
    ASSETS_DUE_SOON_PATH,
    ASSETS_OVERDUE_PATH,
    ASSETS_PATH,
    OWNERS_PATH,
)
from certwatch.domain.asset_values import EXPIRY_STATUS_DUE_SOON, EXPIRY_STATUS_OVERDUE
from tests.api_fakes import api_client
from tests.asset_builders import valid_new_asset
from tests.asset_fakes import DEFAULT_OWNER_EMAIL, DEFAULT_OWNER_NAME

OVERDUE_ASSET_NAME = "GitHub Actions deploy token"
DUE_SOON_ASSET_NAME = "staging.internal TLS"
OK_ASSET_NAME = "Payment gateway client secret"
OVERDUE_EXPIRY_DATE = "2026-12-21"
DUE_SOON_EXPIRY_DATE = "2027-01-07"
OK_EXPIRY_DATE = "2027-01-15"


def test_due_soon_returns_only_due_soon_assets() -> None:
    client = _client_with_mixed_expiry_assets()

    response = client.get(ASSETS_DUE_SOON_PATH)

    assert response.status_code == HTTPStatus.OK
    assert [asset["name"] for asset in response.json()] == [DUE_SOON_ASSET_NAME]
    assert response.json()[0]["expiry_status"] == EXPIRY_STATUS_DUE_SOON


def test_overdue_returns_only_overdue_assets() -> None:
    client = _client_with_mixed_expiry_assets()

    response = client.get(ASSETS_OVERDUE_PATH)

    assert response.status_code == HTTPStatus.OK
    assert [asset["name"] for asset in response.json()] == [OVERDUE_ASSET_NAME]
    assert response.json()[0]["expiry_status"] == EXPIRY_STATUS_OVERDUE


def test_due_soon_returns_an_empty_list() -> None:
    client = _client_with_owner()
    client.post(
        ASSETS_PATH, json=asdict(valid_new_asset(expiry_date=OK_EXPIRY_DATE))
    )

    response = client.get(ASSETS_DUE_SOON_PATH)

    assert response.json() == []


def test_overdue_returns_an_empty_list() -> None:
    client = _client_with_owner()
    client.post(
        ASSETS_PATH, json=asdict(valid_new_asset(expiry_date=OK_EXPIRY_DATE))
    )

    response = client.get(ASSETS_OVERDUE_PATH)

    assert response.json() == []


def test_due_soon_includes_owner_name() -> None:
    client = _client_with_owner()
    client.post(
        ASSETS_PATH,
        json=asdict(
            valid_new_asset(
                name=DUE_SOON_ASSET_NAME, expiry_date=DUE_SOON_EXPIRY_DATE
            )
        ),
    )

    response = client.get(ASSETS_DUE_SOON_PATH)

    assert response.json()[0]["owner_name"] == DEFAULT_OWNER_NAME


def _client_with_mixed_expiry_assets() -> TestClient:
    client = _client_with_owner()
    client.post(
        ASSETS_PATH,
        json=asdict(
            valid_new_asset(
                name=OVERDUE_ASSET_NAME, expiry_date=OVERDUE_EXPIRY_DATE
            )
        ),
    )
    client.post(
        ASSETS_PATH,
        json=asdict(
            valid_new_asset(
                name=DUE_SOON_ASSET_NAME, expiry_date=DUE_SOON_EXPIRY_DATE
            )
        ),
    )
    client.post(
        ASSETS_PATH,
        json=asdict(
            valid_new_asset(name=OK_ASSET_NAME, expiry_date=OK_EXPIRY_DATE)
        ),
    )
    return client


def _client_with_owner() -> TestClient:
    client = api_client()
    client.post(
        OWNERS_PATH,
        json={"name": DEFAULT_OWNER_NAME, "email": DEFAULT_OWNER_EMAIL},
    )
    return client
