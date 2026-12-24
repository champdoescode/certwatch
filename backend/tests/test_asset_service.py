"""Checks for asset registration rules."""

import pytest

from certwatch.domain.asset import NewAsset
from certwatch.domain.asset_errors import AssetValidationError
from certwatch.domain.asset_values import (
    ASSET_TYPE_CERTIFICATE,
    ENVIRONMENT_DEV,
    ENVIRONMENT_PROD,
    LIFECYCLE_STATUS_ACTIVE,
)
from certwatch.domain.owner import Owner
from certwatch.domain.owner_errors import OwnerNotFoundError
from certwatch.services.asset_service import AssetService
from tests.asset_builders import valid_new_asset
from tests.asset_fakes import InMemoryAssetRepository, service_with_owner
from tests.owner_fakes import InMemoryOwnerLookup

FIRST_OWNER_ID = 1
MISSING_OWNER_ID = 7


def test_add_asset_trims_name() -> None:
    service = service_with_owner()

    asset = service.add_asset(_padded_new_asset())

    assert asset.name == "api.company.com TLS"


def test_add_asset_trims_service_name() -> None:
    service = service_with_owner()

    asset = service.add_asset(_padded_new_asset())

    assert asset.service_name == "edge-gateway"


def test_add_asset_trims_notes() -> None:
    service = service_with_owner()

    asset = service.add_asset(_padded_new_asset())

    assert asset.notes == "rotate before Friday"


def test_add_asset_stores_new_assets_as_active() -> None:
    service = service_with_owner()

    asset = service.add_asset(valid_new_asset())

    assert asset.status == LIFECYCLE_STATUS_ACTIVE


def test_add_asset_keeps_the_chosen_owner() -> None:
    service = service_with_owner()

    asset = service.add_asset(valid_new_asset())

    assert asset.owner_id == FIRST_OWNER_ID


def test_add_asset_rejects_empty_name() -> None:
    service = service_with_owner()

    with pytest.raises(AssetValidationError, match="Asset name"):
        service.add_asset(valid_new_asset(name="   "))


def test_add_asset_rejects_empty_service_name() -> None:
    service = service_with_owner()

    with pytest.raises(AssetValidationError, match="Service name"):
        service.add_asset(valid_new_asset(service_name="   "))


def test_add_asset_rejects_unknown_asset_type() -> None:
    service = service_with_owner()

    with pytest.raises(AssetValidationError, match="Asset type"):
        service.add_asset(valid_new_asset(asset_type="password"))


def test_add_asset_rejects_unknown_environment() -> None:
    service = service_with_owner()

    with pytest.raises(AssetValidationError, match="Asset environment"):
        service.add_asset(valid_new_asset(environment="staging"))


def test_add_asset_rejects_invalid_expiry_date() -> None:
    service = service_with_owner()

    with pytest.raises(AssetValidationError, match="Expiry date"):
        service.add_asset(valid_new_asset(expiry_date="15-01-2027"))


def test_add_asset_rejects_impossible_calendar_date() -> None:
    service = service_with_owner()

    with pytest.raises(AssetValidationError, match="Expiry date"):
        service.add_asset(valid_new_asset(expiry_date="2027-02-31"))


def test_add_asset_rejects_missing_owner() -> None:
    service = AssetService(InMemoryAssetRepository(), InMemoryOwnerLookup())

    with pytest.raises(OwnerNotFoundError, match=str(MISSING_OWNER_ID)):
        service.add_asset(valid_new_asset(owner_id=MISSING_OWNER_ID))


def test_add_asset_allows_the_same_name_more_than_once() -> None:
    assets = InMemoryAssetRepository()
    owners = InMemoryOwnerLookup()
    owners.add(Owner(id=FIRST_OWNER_ID, name="Alice Platform", email="alice@example.com"))
    service = AssetService(assets, owners)

    service.add_asset(valid_new_asset(environment=ENVIRONMENT_DEV))
    service.add_asset(valid_new_asset(environment=ENVIRONMENT_PROD))

    assert len(assets.list_all()) == 2


def _padded_new_asset() -> NewAsset:
    return NewAsset(
        name="  api.company.com TLS  ",
        asset_type=ASSET_TYPE_CERTIFICATE,
        environment=ENVIRONMENT_PROD,
        expiry_date="2027-01-15",
        owner_id=FIRST_OWNER_ID,
        service_name="  edge-gateway  ",
        notes="  rotate before Friday  ",
    )
