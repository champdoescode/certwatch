"""In-memory fakes for asset service tests."""

from dataclasses import replace
from datetime import date

from certwatch.config.settings_keys import DEFAULT_DUE_SOON_DAYS
from certwatch.domain.asset import Asset, AssetUpdate, NewAsset
from certwatch.domain.asset_errors import AssetNotFoundError
from certwatch.domain.asset_values import LIFECYCLE_STATUS_ACTIVE
from certwatch.domain.owner import Owner
from certwatch.policies.expiry_policy import DefaultExpiryPolicy
from certwatch.services.asset_service import AssetService, AssetServiceDependencies
from certwatch.services.expiry_classifier import ExpiryClassifier
from tests.fixed_clock import FixedClock
from tests.owner_fakes import InMemoryOwnerLookup
from tests.project_fakes import InMemoryProjectRepository, projects_with_default

DEFAULT_OWNER_ID = 1
DEFAULT_OWNER_NAME = "Alice Platform"
DEFAULT_OWNER_EMAIL = "alice@example.com"
TEST_TODAY = date(2026, 12, 24)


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
            project_id=new_asset.project_id,
            service_name=new_asset.service_name,
            notes=new_asset.notes,
            status=LIFECYCLE_STATUS_ACTIVE,
        )
        self._assets.append(asset)
        self._next_id += 1
        return asset

    def list_all(self) -> list[Asset]:
        return sorted(self._assets, key=_asset_list_order)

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

    def update_owner(self, asset_id: int, owner_id: int) -> Asset:
        for index, asset in enumerate(self._assets):
            if asset.id == asset_id:
                updated_asset = replace(asset, owner_id=owner_id)
                self._assets[index] = updated_asset
                return updated_asset
        raise AssetNotFoundError(asset_id)

    def update_expiry(self, asset_id: int, expiry_date: str) -> Asset:
        for index, asset in enumerate(self._assets):
            if asset.id == asset_id:
                updated_asset = _asset_with_expiry(asset, expiry_date)
                self._assets[index] = updated_asset
                return updated_asset
        raise AssetNotFoundError(asset_id)


def default_expiry_classifier(today: date = TEST_TODAY) -> ExpiryClassifier:
    return ExpiryClassifier(
        DefaultExpiryPolicy(DEFAULT_DUE_SOON_DAYS),
        FixedClock(today),
    )


def asset_service(
    assets: InMemoryAssetRepository,
    owners: InMemoryOwnerLookup,
    today: date = TEST_TODAY,
    projects: InMemoryProjectRepository | None = None,
) -> AssetService:
    project_store = projects if projects is not None else projects_with_default()
    return AssetService(
        AssetServiceDependencies(
            assets=assets,
            owners=owners,
            projects=project_store,
            expiry=default_expiry_classifier(today),
        )
    )


def service_with_owner() -> AssetService:
    owners = InMemoryOwnerLookup()
    owners.add(
        Owner(
            id=DEFAULT_OWNER_ID,
            name=DEFAULT_OWNER_NAME,
            email=DEFAULT_OWNER_EMAIL,
        )
    )
    return asset_service(InMemoryAssetRepository(), owners)


def _updated_asset(asset: Asset, asset_update: AssetUpdate) -> Asset:
    return Asset(
        id=asset.id,
        name=asset_update.name,
        asset_type=asset_update.asset_type,
        environment=asset_update.environment,
        expiry_date=asset_update.expiry_date,
        owner_id=asset_update.owner_id,
        project_id=asset_update.project_id,
        service_name=asset_update.service_name,
        notes=asset_update.notes,
        status=asset.status,
    )


def _asset_with_expiry(asset: Asset, expiry_date: str) -> Asset:
    return replace(asset, expiry_date=expiry_date)


def _asset_list_order(asset: Asset) -> tuple[str, int]:
    return (asset.name, asset.id)
