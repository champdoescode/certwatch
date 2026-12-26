"""Asset summary counts and classified report lists."""

from typing import Protocol

from certwatch.domain.asset import Asset, AssetView
from certwatch.domain.asset_values import (
    EXPIRY_STATUS_DUE_SOON,
    EXPIRY_STATUS_OK,
    EXPIRY_STATUS_OVERDUE,
)
from certwatch.domain.owner import Owner
from certwatch.domain.project import Project
from certwatch.domain.report import AssetSummary
from certwatch.services.asset_validation import require_environment
from certwatch.services.asset_view import classified_asset_view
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


class ProjectLookup(Protocol):
    def get_by_id(self, project_id: int) -> Project: ...


class ReportService:
    def __init__(
        self,
        assets: AssetLister,
        owners: OwnerLookup,
        projects: ProjectLookup,
        expiry: ExpiryClassifier,
    ) -> None:
        self._assets = assets
        self._owners = owners
        self._projects = projects
        self._expiry = expiry

    def build_summary(self) -> AssetSummary:
        return self.build_summary_from(self._classified_assets())

    def build_summary_from(self, classified_assets: list[AssetView]) -> AssetSummary:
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

    def list_assets_for_owner(self, owner_id: int) -> list[AssetView]:
        self._owners.get_by_id(owner_id)
        return [
            asset
            for asset in self._classified_assets()
            if asset.owner_id == owner_id
        ]

    def list_assets_for_environment(self, environment: str) -> list[AssetView]:
        cleaned_environment = require_environment(environment)
        return [
            asset
            for asset in self._classified_assets()
            if asset.environment == cleaned_environment
        ]

    def classified_assets(self) -> list[AssetView]:
        return self._classified_assets()

    def _classified_assets(self) -> list[AssetView]:
        owner_names: dict[int, str] = {}
        project_names: dict[int, str] = {}
        return [
            self._classified_asset(asset, owner_names, project_names)
            for asset in self._assets.list_all()
        ]

    def _classified_asset(
        self,
        asset: Asset,
        owner_names: dict[int, str],
        project_names: dict[int, str],
    ) -> AssetView:
        classification = self._expiry.classify(asset.expiry_date)
        return classified_asset_view(
            asset,
            self._owner_name(asset.owner_id, owner_names),
            self._project_name(asset.project_id, project_names),
            classification,
        )

    def _owner_name(self, owner_id: int, owner_names: dict[int, str]) -> str:
        cached_name = owner_names.get(owner_id)
        if cached_name is not None:
            return cached_name
        owner_name = self._owners.get_by_id(owner_id).name
        owner_names[owner_id] = owner_name
        return owner_name

    def _project_name(
        self, project_id: int, project_names: dict[int, str]
    ) -> str:
        cached_name = project_names.get(project_id)
        if cached_name is not None:
            return cached_name
        project_name = self._projects.get_by_id(project_id).name
        project_names[project_id] = project_name
        return project_name
