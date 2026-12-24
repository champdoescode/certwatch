"""Checks for listing and viewing assets."""

import pytest

from certwatch.domain.asset_errors import AssetNotFoundError
from certwatch.domain.asset_values import ENVIRONMENT_DEV, ENVIRONMENT_PROD
from certwatch.domain.owner import Owner
from certwatch.services.asset_service import AssetService
from tests.asset_builders import valid_new_asset
from tests.asset_fakes import InMemoryAssetRepository, service_with_owner
from tests.owner_fakes import InMemoryOwnerLookup

MISSING_ASSET_ID = 9
FIRST_OWNER_ID = 1
SECOND_OWNER_ID = 2


def test_list_assets_returns_empty_when_none_exist() -> None:
    service = service_with_owner()

    assets = service.list_assets()

    assert assets == []


def test_list_assets_includes_owner_name() -> None:
    service = service_with_owner()
    service.add_asset(valid_new_asset())

    assets = service.list_assets()

    assert assets[0].owner_name == "Alice Platform"


def test_list_assets_returns_saved_assets() -> None:
    service = service_with_owner()
    service.add_asset(valid_new_asset(environment=ENVIRONMENT_DEV))
    service.add_asset(valid_new_asset(environment=ENVIRONMENT_PROD))

    assets = service.list_assets()

    assert [asset.environment for asset in assets] == [
        ENVIRONMENT_DEV,
        ENVIRONMENT_PROD,
    ]


def test_get_asset_returns_the_saved_name() -> None:
    service = service_with_owner()
    saved = service.add_asset(valid_new_asset())

    asset = service.get_asset(saved.id)

    assert asset.name == "api.company.com TLS"


def test_get_asset_includes_owner_name() -> None:
    service = service_with_owner()
    saved = service.add_asset(valid_new_asset())

    asset = service.get_asset(saved.id)

    assert asset.owner_name == "Alice Platform"


def test_get_asset_returns_the_service_name() -> None:
    service = service_with_owner()
    saved = service.add_asset(valid_new_asset())

    asset = service.get_asset(saved.id)

    assert asset.service_name == "edge-gateway"


def test_get_asset_rejects_missing_asset() -> None:
    service = service_with_owner()

    with pytest.raises(AssetNotFoundError, match=str(MISSING_ASSET_ID)):
        service.get_asset(MISSING_ASSET_ID)


def test_list_assets_orders_by_name_then_id() -> None:
    owners = InMemoryOwnerLookup()
    owners.add(Owner(id=FIRST_OWNER_ID, name="Alice Platform", email="alice@example.com"))
    owners.add(Owner(id=SECOND_OWNER_ID, name="Bob Security", email="bob@example.com"))
    service = AssetService(InMemoryAssetRepository(), owners)
    service.add_asset(valid_new_asset(owner_id=FIRST_OWNER_ID))
    service.add_asset(valid_new_asset(owner_id=SECOND_OWNER_ID, name="GitHub token"))

    assets = service.list_assets()

    assert [asset.name for asset in assets] == [
        "GitHub token",
        "api.company.com TLS",
    ]


def test_list_assets_looks_up_each_owner() -> None:
    owners = InMemoryOwnerLookup()
    owners.add(Owner(id=FIRST_OWNER_ID, name="Alice Platform", email="alice@example.com"))
    owners.add(Owner(id=SECOND_OWNER_ID, name="Bob Security", email="bob@example.com"))
    service = AssetService(InMemoryAssetRepository(), owners)
    service.add_asset(valid_new_asset(owner_id=FIRST_OWNER_ID))
    service.add_asset(valid_new_asset(owner_id=SECOND_OWNER_ID, name="GitHub token"))

    assets = service.list_assets()

    assert [asset.owner_name for asset in assets] == [
        "Bob Security",
        "Alice Platform",
    ]
