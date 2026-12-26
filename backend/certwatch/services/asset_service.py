"""Asset registration, listing, detail, update, and owner reassignment."""

from dataclasses import dataclass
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
from certwatch.domain.project import Project
from certwatch.services.asset_validation import as_asset_update, as_new_asset
from certwatch.services.asset_view import classified_asset_view
from certwatch.services.expiry_classifier import ExpiryClassifier


class AssetStore(Protocol):
    def add(self, new_asset: NewAsset) -> Asset: ...

    def list_all(self) -> list[Asset]: ...

    def get_by_id(self, asset_id: int) -> Asset: ...

    def update(self, asset_id: int, asset_update: AssetUpdate) -> Asset: ...

    def update_owner(self, asset_id: int, owner_id: int) -> Asset: ...


class OwnerLookup(Protocol):
    def get_by_id(self, owner_id: int) -> Owner: ...


class ProjectLookup(Protocol):
    def get_by_id(self, project_id: int) -> Project: ...


@dataclass(frozen=True)
class AssetServiceDependencies:
    assets: AssetStore
    owners: OwnerLookup
    projects: ProjectLookup
    expiry: ExpiryClassifier


class AssetService:
    def __init__(self, dependencies: AssetServiceDependencies) -> None:
        self._assets = dependencies.assets
        self._owners = dependencies.owners
        self._projects = dependencies.projects
        self._expiry = dependencies.expiry

    def add_asset(self, new_asset: NewAsset) -> Asset:
        cleaned_asset = as_new_asset(new_asset)
        self._require_owner(cleaned_asset.owner_id)
        self._require_project(cleaned_asset.project_id)
        return self._assets.add(cleaned_asset)

    def list_assets(self) -> list[AssetView]:
        names = _NameCache()
        return [
            self._asset_view(asset, names)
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
        self._require_project(cleaned_update.project_id)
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
        return self._asset_view(asset, _NameCache())

    def _asset_view(self, asset: Asset, names: "_NameCache") -> AssetView:
        classification = self._expiry.classify(asset.expiry_date)
        return classified_asset_view(
            asset,
            self._owner_name(asset.owner_id, names),
            self._project_name(asset.project_id, names),
            classification,
        )

    def _require_owner(self, owner_id: int) -> None:
        self._owners.get_by_id(owner_id)

    def _require_project(self, project_id: int) -> None:
        self._projects.get_by_id(project_id)

    def _require_asset(self, asset_id: int) -> None:
        self._assets.get_by_id(asset_id)

    def _owner_name(self, owner_id: int, names: "_NameCache") -> str:
        cached_name = names.owners.get(owner_id)
        if cached_name is not None:
            return cached_name
        owner_name = self._owners.get_by_id(owner_id).name
        names.owners[owner_id] = owner_name
        return owner_name

    def _project_name(self, project_id: int, names: "_NameCache") -> str:
        cached_name = names.projects.get(project_id)
        if cached_name is not None:
            return cached_name
        project_name = self._projects.get_by_id(project_id).name
        names.projects[project_id] = project_name
        return project_name


class _NameCache:
    def __init__(self) -> None:
        self.owners: dict[int, str] = {}
        self.projects: dict[int, str] = {}


def _is_active_with_expiry(asset: AssetView, expiry_status: str) -> bool:
    return (
        asset.status == LIFECYCLE_STATUS_ACTIVE
        and asset.expiry_status == expiry_status
    )
