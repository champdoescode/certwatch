"""Project registration, listing, and action summary."""

from typing import Protocol

from certwatch.domain.account import Account
from certwatch.domain.asset import AssetView
from certwatch.domain.asset_values import (
    EXPIRY_STATUS_DUE_SOON,
    EXPIRY_STATUS_OK,
    EXPIRY_STATUS_OVERDUE,
)
from certwatch.domain.auth_errors import AccessDeniedError
from certwatch.domain.owner import Owner
from certwatch.domain.project import Project, ProjectSummary, ProjectView
from certwatch.domain.project_errors import (
    DuplicateProjectNameError,
    ProjectValidationError,
)
from certwatch.domain.roles import ROLE_ADMIN
from certwatch.services.project_messages import EMPTY_PROJECT_NAME


class ProjectStore(Protocol):
    def add(self, name: str, owner_id: int) -> Project: ...

    def list_all(self) -> list[Project]: ...

    def list_for_owner(self, owner_id: int) -> list[Project]: ...

    def get_by_id(self, project_id: int) -> Project: ...

    def name_exists_for_owner(self, owner_id: int, name: str) -> bool: ...


class OwnerLookup(Protocol):
    def get_by_id(self, owner_id: int) -> Owner: ...


class AssetCatalog(Protocol):
    def list_assets(self) -> list[AssetView]: ...


class ProjectService:
    def __init__(
        self,
        projects: ProjectStore,
        owners: OwnerLookup,
        assets: AssetCatalog,
    ) -> None:
        self._projects = projects
        self._owners = owners
        self._assets = assets

    def add_project(self, name: str, owner_id: int) -> Project:
        cleaned_name = _require_name(name)
        self._owners.get_by_id(owner_id)
        if self._projects.name_exists_for_owner(owner_id, cleaned_name):
            raise DuplicateProjectNameError(cleaned_name)
        return self._projects.add(cleaned_name, owner_id)

    def list_projects_for_console(self) -> list[Project]:
        return self._projects.list_all()

    def list_projects(self, account: Account) -> list[ProjectView]:
        return [
            self._project_view(project)
            for project in self._visible_projects(account)
        ]

    def get_project(self, account: Account, project_id: int) -> ProjectView:
        project = self._projects.get_by_id(project_id)
        self._require_visible(account, project)
        return self._project_view(project)

    def list_project_assets(
        self, account: Account, project_id: int
    ) -> list[AssetView]:
        self.get_project(account, project_id)
        return [
            asset
            for asset in self._assets.list_assets()
            if asset.project_id == project_id
        ]

    def build_summary(self, account: Account) -> ProjectSummary:
        projects = tuple(self.list_projects(account))
        overdue_count = _status_count(projects, EXPIRY_STATUS_OVERDUE)
        due_soon_count = _status_count(projects, EXPIRY_STATUS_DUE_SOON)
        ok_count = _status_count(projects, EXPIRY_STATUS_OK)
        return ProjectSummary(
            total_projects=len(projects),
            projects_needing_action=overdue_count + due_soon_count,
            overdue_project_count=overdue_count,
            due_soon_project_count=due_soon_count,
            ok_project_count=ok_count,
            projects=projects,
        )

    def require_visible_project(self, account: Account, project_id: int) -> Project:
        project = self._projects.get_by_id(project_id)
        self._require_visible(account, project)
        return project

    def _visible_projects(self, account: Account) -> list[Project]:
        if account.role == ROLE_ADMIN:
            return self._projects.list_all()
        if account.owner_id is None:
            raise AccessDeniedError()
        return self._projects.list_for_owner(account.owner_id)

    def _require_visible(self, account: Account, project: Project) -> None:
        if account.role == ROLE_ADMIN:
            return
        if account.owner_id == project.owner_id:
            return
        raise AccessDeniedError()

    def _project_view(self, project: Project) -> ProjectView:
        assets = [
            asset
            for asset in self._assets.list_assets()
            if asset.project_id == project.id
        ]
        overdue_count = _asset_status_count(assets, EXPIRY_STATUS_OVERDUE)
        due_soon_count = _asset_status_count(assets, EXPIRY_STATUS_DUE_SOON)
        ok_count = _asset_status_count(assets, EXPIRY_STATUS_OK)
        return ProjectView(
            id=project.id,
            name=project.name,
            owner_id=project.owner_id,
            owner_name=self._owners.get_by_id(project.owner_id).name,
            asset_count=len(assets),
            overdue_count=overdue_count,
            due_soon_count=due_soon_count,
            ok_count=ok_count,
            action_status=_action_status(overdue_count, due_soon_count),
        )


def _require_name(name: str) -> str:
    cleaned_name = name.strip()
    if cleaned_name == "":
        raise ProjectValidationError(EMPTY_PROJECT_NAME)
    return cleaned_name


def _action_status(overdue_count: int, due_soon_count: int) -> str:
    if overdue_count > 0:
        return EXPIRY_STATUS_OVERDUE
    if due_soon_count > 0:
        return EXPIRY_STATUS_DUE_SOON
    return EXPIRY_STATUS_OK


def _status_count(projects: tuple[ProjectView, ...], action_status: str) -> int:
    return len(
        [project for project in projects if project.action_status == action_status]
    )


def _asset_status_count(assets: list[AssetView], expiry_status: str) -> int:
    return len(
        [asset for asset in assets if asset.expiry_status == expiry_status]
    )
