"""In-memory fakes for asset service tests."""

from certwatch.domain.asset import LIFECYCLE_STATUS_ACTIVE, Asset, NewAsset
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


def service_with_owner() -> AssetService:
    owners = InMemoryOwnerLookup()
    owners.add(Owner(id=1, name="Alice Platform", email="alice@example.com"))
    return AssetService(InMemoryAssetRepository(), owners)
