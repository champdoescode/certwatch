"""Checks for the demo seed HTTP route."""

from http import HTTPStatus

from certwatch.api.api_messages import ASSETS_PATH, DEMO_SEED_PATH, OWNERS_PATH
from certwatch.domain.owner_errors import DuplicateOwnerEmailError
from certwatch.services.demo_seed_data import (
    ALICE_EMAIL,
    DEMO_ASSETS,
    DEMO_OWNERS,
    DEMO_RENEWALS,
)
from tests.api_fakes import api_client

EXPECTED_OWNER_COUNT = len(DEMO_OWNERS)
EXPECTED_ASSET_COUNT = len(DEMO_ASSETS)
EXPECTED_RENEWAL_COUNT = len(DEMO_RENEWALS)


def test_demo_seed_returns_the_loaded_counts() -> None:
    client = api_client()

    response = client.post(DEMO_SEED_PATH)

    assert response.status_code == HTTPStatus.CREATED
    assert response.json() == {
        "owner_count": EXPECTED_OWNER_COUNT,
        "asset_count": EXPECTED_ASSET_COUNT,
        "renewal_count": EXPECTED_RENEWAL_COUNT,
    }


def test_demo_seed_saves_owners_and_assets() -> None:
    client = api_client()
    client.post(DEMO_SEED_PATH)

    owners = client.get(OWNERS_PATH)
    assets = client.get(ASSETS_PATH)

    assert len(owners.json()) == EXPECTED_OWNER_COUNT
    assert len(assets.json()) == EXPECTED_ASSET_COUNT


def test_demo_seed_rejects_a_second_load() -> None:
    client = api_client()
    client.post(DEMO_SEED_PATH)

    response = client.post(DEMO_SEED_PATH)

    assert response.status_code == HTTPStatus.CONFLICT
    assert response.json()["detail"] == str(
        DuplicateOwnerEmailError(ALICE_EMAIL)
    )
