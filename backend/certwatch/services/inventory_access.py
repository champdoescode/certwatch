"""Limit inventory reads and writes to the signed-in account."""

from certwatch.domain.account import Account
from certwatch.domain.asset import AssetView
from certwatch.domain.auth_errors import AccessDeniedError
from certwatch.domain.roles import ROLE_ADMIN
from certwatch.services.asset_service import AssetService
from certwatch.services.project_service import ProjectService


class InventoryAccess:
    def __init__(self, projects: ProjectService, assets: AssetService) -> None:
        self._projects = projects
        self._assets = assets

    def list_assets(self, account: Account) -> list[AssetView]:
        visible_ids = self._visible_project_ids(account)
        return [
            asset
            for asset in self._assets.list_assets()
            if asset.project_id in visible_ids
        ]

    def list_due_soon_assets(self, account: Account) -> list[AssetView]:
        visible_ids = self._visible_project_ids(account)
        return [
            asset
            for asset in self._assets.list_due_soon_assets()
            if asset.project_id in visible_ids
        ]

    def list_overdue_assets(self, account: Account) -> list[AssetView]:
        visible_ids = self._visible_project_ids(account)
        return [
            asset
            for asset in self._assets.list_overdue_assets()
            if asset.project_id in visible_ids
        ]

    def get_asset(self, account: Account, asset_id: int) -> AssetView:
        asset = self._assets.get_asset(asset_id)
        self._projects.require_visible_project(account, asset.project_id)
        return asset

    def require_admin(self, account: Account) -> None:
        if account.role == ROLE_ADMIN:
            return
        raise AccessDeniedError()

    def _visible_project_ids(self, account: Account) -> set[int]:
        return {project.id for project in self._projects.list_projects(account)}
