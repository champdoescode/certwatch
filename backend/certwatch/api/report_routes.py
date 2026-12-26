"""HTTP routes for summary, owner, and environment reports."""

from fastapi import APIRouter, Depends

from certwatch.api.api_messages import (
    REPORTS_ENVIRONMENT_PATH,
    REPORTS_OWNER_PATH,
    REPORTS_SUMMARY_PATH,
)
from certwatch.api.auth_access import current_account
from certwatch.api.json_mapping import asset_view_json, summary_json
from certwatch.api.service_access import current_services
from certwatch.domain.account import Account
from certwatch.domain.auth_errors import AccessDeniedError
from certwatch.domain.roles import ROLE_ADMIN
from certwatch.service_wiring import AppServices

report_router = APIRouter()


@report_router.get(REPORTS_SUMMARY_PATH)
def summary_report(
    account: Account = Depends(current_account),
    services: AppServices = Depends(current_services),
) -> dict[str, object]:
    visible_assets = services.inventory.list_assets(account)
    return summary_json(services.reports.build_summary_from(visible_assets))


@report_router.get(REPORTS_OWNER_PATH)
def report_by_owner(
    owner_id: int,
    account: Account = Depends(current_account),
    services: AppServices = Depends(current_services),
) -> list[dict[str, object]]:
    _require_owner_report_access(account, owner_id)
    visible_ids = {asset.id for asset in services.inventory.list_assets(account)}
    return [
        asset_view_json(asset)
        for asset in services.reports.list_assets_for_owner(owner_id)
        if asset.id in visible_ids
    ]


@report_router.get(REPORTS_ENVIRONMENT_PATH)
def report_by_environment(
    environment: str,
    account: Account = Depends(current_account),
    services: AppServices = Depends(current_services),
) -> list[dict[str, object]]:
    assets = services.reports.list_assets_for_environment(environment)
    visible_ids = {asset.id for asset in services.inventory.list_assets(account)}
    return [
        asset_view_json(asset)
        for asset in assets
        if asset.id in visible_ids
    ]


def _require_owner_report_access(account: Account, owner_id: int) -> None:
    if account.role == ROLE_ADMIN:
        return
    if account.owner_id == owner_id:
        return
    raise AccessDeniedError()
