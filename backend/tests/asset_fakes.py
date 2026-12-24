"""In-memory fakes for asset service tests."""

from certwatch.domain.asset import (
    LIFECYCLE_STATUS_ACTIVE,
    Asset,
    AssetUpdate,
    NewAsset,
)
from certwatch.domain.errors import AssetNotFoundError, OwnerNotFoundError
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

    def get_by_id(self, asset_id: int) -> Asset:
        for asset in self._assets:
            if asset.id == asset_id:
                return asset
        raise AssetNotFoundError(asset_id)

    def update(self, asset_id: int, asset_update: AssetUpdate) -> Asset:
        for index, asset in enumerate(self._assets):
            if asset.id == asset_id:
                updated_asset = _updated_asset(asset, asset_update)
                self._assets[index] = updated_asset
                return updated_asset
        raise AssetNotFoundError(asset_id)


def _updated_asset(asset: Asset, asset_update: AssetUpdate) -> Asset:
    return Asset(
        id=asset.id,
        name=asset_update.name,
        asset_type=asset_update.asset_type,
        environment=asset_update.environment,
        expiry_date=asset_update.expiry_date,
        owner_id=asset_update.owner_id,
        service_name=asset_update.service_name,
        notes=asset_update.notes,
        status=asset.status,
    )


def service_with_owner() -> AssetService:
    owners = InMemoryOwnerLookup()
    owners.add(Owner(id=1, name="Alice Platform", email="alice@example.com"))
    return AssetService(InMemoryAssetRepository(), owners)
