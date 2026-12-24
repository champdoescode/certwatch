"""Checks for listing and viewing assets."""

import pytest

from certwatch.domain.asset import ENVIRONMENT_DEV, ENVIRONMENT_PROD
from certwatch.domain.errors import AssetNotFoundError
from certwatch.domain.owner import Owner
from certwatch.services.asset_service import AssetService
from tests.asset_fakes import (
    InMemoryAssetRepository,
    InMemoryOwnerLookup,
    service_with_owner,
)
from tests.test_asset_service import valid_new_asset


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


def test_get_asset_returns_detail_with_owner_name() -> None:
    service = service_with_owner()
    saved = service.add_asset(valid_new_asset())

    asset = service.get_asset(saved.id)

    assert asset.name == "api.company.com TLS"
    assert asset.owner_name == "Alice Platform"
    assert asset.service_name == "edge-gateway"


def test_get_asset_rejects_missing_asset() -> None:
    service = service_with_owner()

    with pytest.raises(AssetNotFoundError, match="9"):
        service.get_asset(9)


def test_list_assets_looks_up_each_owner() -> None:
    owners = InMemoryOwnerLookup()
    owners.add(Owner(id=1, name="Alice Platform", email="alice@example.com"))
    owners.add(Owner(id=2, name="Bob Security", email="bob@example.com"))
    service = AssetService(InMemoryAssetRepository(), owners)
    service.add_asset(valid_new_asset(owner_id=1))
    service.add_asset(valid_new_asset(owner_id=2, name="GitHub token"))

    assets = service.list_assets()

    assert [asset.owner_name for asset in assets] == [
        "Alice Platform",
        "Bob Security",
    ]
