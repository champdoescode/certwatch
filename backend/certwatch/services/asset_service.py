"""Asset registration, listing, detail, update, and owner reassignment."""

from typing import Protocol

from certwatch.domain.asset import (
    Asset,
    AssetUpdate,
    AssetView,
    NewAsset,
)
from certwatch.domain.asset_values import (
    EXPIRY_STATUS_DUE_SOON,
    EXPIRY_STATUS_OVERDUE,
    LIFECYCLE_STATUS_ACTIVE,
)
from certwatch.domain.owner import Owner
from certwatch.services.asset_validation import as_asset_update, as_new_asset
from certwatch.services.expiry_classifier import ExpiryClassifier


class AssetStore(Protocol):
    def add(self, new_asset: NewAsset) -> Asset: ...

    def list_all(self) -> list[Asset]: ...

    def get_by_id(self, asset_id: int) -> Asset: ...

    def update(self, asset_id: int, asset_update: AssetUpdate) -> Asset: ...

    def update_owner(self, asset_id: int, owner_id: int) -> Asset: ...


class OwnerLookup(Protocol):
    def get_by_id(self, owner_id: int) -> Owner: ...


class AssetService:
    def __init__(
        self,
        assets: AssetStore,
        owners: OwnerLookup,
        expiry: ExpiryClassifier,
    ) -> None:
        self._assets = assets
        self._owners = owners
        self._expiry = expiry

    def add_asset(self, new_asset: NewAsset) -> Asset:
        cleaned_asset = as_new_asset(new_asset)
        self._require_owner(cleaned_asset.owner_id)
        return self._assets.add(cleaned_asset)

    def list_assets(self) -> list[AssetView]:
        owner_names: dict[int, str] = {}
        return [
            self._asset_view(asset, self._owner_name(asset.owner_id, owner_names))
            for asset in self._assets.list_all()
        ]

    def list_due_soon_assets(self) -> list[AssetView]:
        return self._list_active_assets_by_expiry(EXPIRY_STATUS_DUE_SOON)

    def list_overdue_assets(self) -> list[AssetView]:
        return self._list_active_assets_by_expiry(EXPIRY_STATUS_OVERDUE)

    def get_asset(self, asset_id: int) -> AssetView:
        return self._to_view(self._assets.get_by_id(asset_id))

    def update_asset(self, asset_id: int, asset_update: AssetUpdate) -> Asset:
        self._require_asset(asset_id)
        cleaned_update = as_asset_update(asset_update)
        self._require_owner(cleaned_update.owner_id)
        return self._assets.update(asset_id, cleaned_update)

    def reassign_owner(self, asset_id: int, new_owner_id: int) -> Asset:
        self._require_asset(asset_id)
        self._require_owner(new_owner_id)
        return self._assets.update_owner(asset_id, new_owner_id)

    def _list_active_assets_by_expiry(self, expiry_status: str) -> list[AssetView]:
        return [
            asset
            for asset in self.list_assets()
            if _is_active_with_expiry(asset, expiry_status)
        ]

    def _to_view(self, asset: Asset) -> AssetView:
        owner = self._owners.get_by_id(asset.owner_id)
        return self._asset_view(asset, owner.name)

    def _asset_view(self, asset: Asset, owner_name: str) -> AssetView:
        classification = self._expiry.classify(asset.expiry_date)
        return AssetView(
            id=asset.id,
            name=asset.name,
            asset_type=asset.asset_type,
            environment=asset.environment,
            expiry_date=asset.expiry_date,
            owner_id=asset.owner_id,
            owner_name=owner_name,
            service_name=asset.service_name,
            notes=asset.notes,
            status=asset.status,
            expiry_status=classification.expiry_status,
            days_until_expiry=classification.days_until_expiry,
        )

    def _require_owner(self, owner_id: int) -> None:
        self._owners.get_by_id(owner_id)

    def _require_asset(self, asset_id: int) -> None:
        self._assets.get_by_id(asset_id)

    def _owner_name(self, owner_id: int, owner_names: dict[int, str]) -> str:
        cached_name = owner_names.get(owner_id)
        if cached_name is not None:
            return cached_name
        owner_name = self._owners.get_by_id(owner_id).name
        owner_names[owner_id] = owner_name
        return owner_name


def _is_active_with_expiry(asset: AssetView, expiry_status: str) -> bool:
    return (
        asset.status == LIFECYCLE_STATUS_ACTIVE
        and asset.expiry_status == expiry_status
    )
