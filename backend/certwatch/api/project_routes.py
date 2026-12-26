"""HTTP routes for project create, list, detail, and project assets."""

from http import HTTPStatus

from fastapi import APIRouter, Depends

from certwatch.api.api_messages import (
    PROJECT_ASSETS_PATH,
    PROJECT_PATH,
    PROJECTS_PATH,
    REPORTS_PROJECTS_PATH,
)
from certwatch.api.auth_access import current_account
from certwatch.api.json_mapping import (
    asset_view_json,
    project_json,
    project_summary_json,
    project_view_json,
)
from certwatch.api.request_models import ProjectCreateRequest
from certwatch.api.service_access import current_services
from certwatch.domain.account import Account
from certwatch.domain.auth_errors import AccessDeniedError
from certwatch.domain.project_errors import ProjectValidationError
from certwatch.domain.roles import ROLE_ADMIN
from certwatch.service_wiring import AppServices

project_router = APIRouter()


@project_router.post(PROJECTS_PATH, status_code=HTTPStatus.CREATED)
def add_project(
    payload: ProjectCreateRequest,
    account: Account = Depends(current_account),
    services: AppServices = Depends(current_services),
) -> dict[str, object]:
    owner_id = _project_owner_id(account, payload.owner_id)
    return project_json(services.projects.add_project(payload.name, owner_id))


@project_router.get(PROJECTS_PATH)
def list_projects(
    account: Account = Depends(current_account),
    services: AppServices = Depends(current_services),
) -> list[dict[str, object]]:
    return [
        project_view_json(project)
        for project in services.projects.list_projects(account)
    ]


@project_router.get(REPORTS_PROJECTS_PATH)
def project_summary(
    account: Account = Depends(current_account),
    services: AppServices = Depends(current_services),
) -> dict[str, object]:
    return project_summary_json(services.projects.build_summary(account))


@project_router.get(PROJECT_PATH)
def view_project(
    project_id: int,
    account: Account = Depends(current_account),
    services: AppServices = Depends(current_services),
) -> dict[str, object]:
    return project_view_json(services.projects.get_project(account, project_id))


@project_router.get(PROJECT_ASSETS_PATH)
def list_project_assets(
    project_id: int,
    account: Account = Depends(current_account),
    services: AppServices = Depends(current_services),
) -> list[dict[str, object]]:
    return [
        asset_view_json(asset)
        for asset in services.projects.list_project_assets(account, project_id)
    ]


def _project_owner_id(account: Account, requested_owner_id: int | None) -> int:
    if account.role == ROLE_ADMIN:
        if requested_owner_id is None:
            raise ProjectValidationError("Project owner is required.")
        return requested_owner_id
    if account.owner_id is None:
        raise AccessDeniedError()
    return account.owner_id
