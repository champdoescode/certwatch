"""Checks for asset registration rules."""

import pytest

from certwatch.domain.asset import (
    ASSET_TYPE_CERTIFICATE,
    ENVIRONMENT_DEV,
    ENVIRONMENT_PROD,
    LIFECYCLE_STATUS_ACTIVE,
    Asset,
    NewAsset,
)
from certwatch.domain.errors import AssetValidationError, OwnerNotFoundError
from certwatch.domain.owner import Owner
from certwatch.services.asset_service import AssetService


class InMemoryOwnerLookup:
    def __init__(self) -> None:
        self._owners: dict[int, Owner] = {}

    def add(self, owner: Owner) -> None:
        self._owners[owner.id] = owner

    def get_by_id(self, owner_id: int) -> Owner:
        owner = self._owners.get(owner_id)
        if owner is None:
            raise OwnerNotFoundError(owner_id)
        return owner


class InMemoryAssetRepository:
    def __init__(self) -> None:
        self._assets: list[Asset] = []
        self._next_id = 1

    def add(self, new_asset: NewAsset) -> Asset:
        asset = Asset(
            id=self._next_id,
            name=new_asset.name,
            asset_type=new_asset.asset_type,
            environment=new_asset.environment,
            expiry_date=new_asset.expiry_date,
            owner_id=new_asset.owner_id,
            service_name=new_asset.service_name,
            notes=new_asset.notes,
            status=LIFECYCLE_STATUS_ACTIVE,
        )
        self._assets.append(asset)
        self._next_id += 1
        return asset

    def list_all(self) -> list[Asset]:
        return list(self._assets)


def test_add_asset_saves_trimmed_metadata_as_active() -> None:
    owners = InMemoryOwnerLookup()
    owners.add(Owner(id=1, name="Alice Platform", email="alice@example.com"))
    service = AssetService(InMemoryAssetRepository(), owners)

    asset = service.add_asset(
        NewAsset(
            name="  api.company.com TLS  ",
            asset_type=ASSET_TYPE_CERTIFICATE,
            environment=ENVIRONMENT_PROD,
            expiry_date="2027-01-15",
            owner_id=1,
            service_name="  edge-gateway  ",
            notes="  rotate before Friday  ",
        )
    )

    assert asset.name == "api.company.com TLS"
    assert asset.service_name == "edge-gateway"
    assert asset.notes == "rotate before Friday"
    assert asset.status == LIFECYCLE_STATUS_ACTIVE
    assert asset.owner_id == 1


def test_add_asset_rejects_empty_name() -> None:
    service = _service_with_owner()

    with pytest.raises(AssetValidationError, match="Asset name"):
        service.add_asset(_valid_new_asset(name="   "))


def test_add_asset_rejects_empty_service_name() -> None:
    service = _service_with_owner()

    with pytest.raises(AssetValidationError, match="Service name"):
        service.add_asset(_valid_new_asset(service_name="   "))


def test_add_asset_rejects_unknown_asset_type() -> None:
    service = _service_with_owner()

    with pytest.raises(AssetValidationError, match="Asset type"):
        service.add_asset(_valid_new_asset(asset_type="password"))


def test_add_asset_rejects_unknown_environment() -> None:
    service = _service_with_owner()

    with pytest.raises(AssetValidationError, match="Asset environment"):
        service.add_asset(_valid_new_asset(environment="staging"))


def test_add_asset_rejects_invalid_expiry_date() -> None:
    service = _service_with_owner()

    with pytest.raises(AssetValidationError, match="Expiry date"):
        service.add_asset(_valid_new_asset(expiry_date="15-01-2027"))


def test_add_asset_rejects_impossible_calendar_date() -> None:
    service = _service_with_owner()

    with pytest.raises(AssetValidationError, match="Expiry date"):
        service.add_asset(_valid_new_asset(expiry_date="2027-02-31"))


def test_add_asset_rejects_missing_owner() -> None:
    service = AssetService(InMemoryAssetRepository(), InMemoryOwnerLookup())

    with pytest.raises(OwnerNotFoundError, match="7"):
        service.add_asset(_valid_new_asset(owner_id=7))


def test_add_asset_allows_the_same_name_more_than_once() -> None:
    assets = InMemoryAssetRepository()
    owners = InMemoryOwnerLookup()
    owners.add(Owner(id=1, name="Alice Platform", email="alice@example.com"))
    service = AssetService(assets, owners)

    service.add_asset(_valid_new_asset(environment=ENVIRONMENT_DEV))
    service.add_asset(_valid_new_asset(environment=ENVIRONMENT_PROD))

    assert len(assets.list_all()) == 2


def _service_with_owner() -> AssetService:
    owners = InMemoryOwnerLookup()
    owners.add(Owner(id=1, name="Alice Platform", email="alice@example.com"))
    return AssetService(InMemoryAssetRepository(), owners)


def _valid_new_asset(**overrides: object) -> NewAsset:
    values: dict[str, object] = {
        "name": "api.company.com TLS",
        "asset_type": ASSET_TYPE_CERTIFICATE,
        "environment": ENVIRONMENT_PROD,
        "expiry_date": "2027-01-15",
        "owner_id": 1,
        "service_name": "edge-gateway",
        "notes": "",
    }
    values.update(overrides)
    return NewAsset(**values)
