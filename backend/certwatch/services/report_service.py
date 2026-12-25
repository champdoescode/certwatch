"""Asset summary counts for operational reports."""

from typing import Protocol

from certwatch.domain.asset import Asset
from certwatch.domain.asset_values import (
    EXPIRY_STATUS_DUE_SOON,
    EXPIRY_STATUS_OK,
    EXPIRY_STATUS_OVERDUE,
)
from certwatch.domain.owner import Owner
from certwatch.domain.report import AssetSummary, ClassifiedAsset
from certwatch.services.expiry_classifier import ExpiryClassifier
from certwatch.services.report_counts import (
    environment_counts,
    owner_counts,
    status_count,
)


class AssetLister(Protocol):
    def list_all(self) -> list[Asset]: ...


class OwnerLookup(Protocol):
    def get_by_id(self, owner_id: int) -> Owner: ...


class ReportService:
    def __init__(
        self,
        assets: AssetLister,
        owners: OwnerLookup,
        expiry: ExpiryClassifier,
    ) -> None:
        self._assets = assets
        self._owners = owners
        self._expiry = expiry

    def build_summary(self) -> AssetSummary:
        classified_assets = self._classified_assets()
        return AssetSummary(
            total_assets=len(classified_assets),
            overdue_count=status_count(
                classified_assets, EXPIRY_STATUS_OVERDUE
            ),
            due_soon_count=status_count(
                classified_assets, EXPIRY_STATUS_DUE_SOON
            ),
            ok_count=status_count(classified_assets, EXPIRY_STATUS_OK),
            counts_by_environment=environment_counts(classified_assets),
            counts_by_owner=owner_counts(classified_assets),
        )

    def _classified_assets(self) -> list[ClassifiedAsset]:
        owner_names: dict[int, str] = {}
        return [
            self._classified_asset(asset, owner_names)
            for asset in self._assets.list_all()
        ]

    def _classified_asset(
        self, asset: Asset, owner_names: dict[int, str]
    ) -> ClassifiedAsset:
        classification = self._expiry.classify(asset.expiry_date)
        return ClassifiedAsset(
            environment=asset.environment,
            owner_id=asset.owner_id,
            owner_name=self._owner_name(asset.owner_id, owner_names),
            expiry_status=classification.expiry_status,
        )

    def _owner_name(self, owner_id: int, owner_names: dict[int, str]) -> str:
        cached_name = owner_names.get(owner_id)
        if cached_name is not None:
            return cached_name
        owner_name = self._owners.get_by_id(owner_id).name
        owner_names[owner_id] = owner_name
        return owner_name
