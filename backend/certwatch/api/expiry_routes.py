"""HTTP routes for due-soon and overdue asset lists."""

from fastapi import APIRouter, Depends

from certwatch.api.api_messages import ASSETS_DUE_SOON_PATH, ASSETS_OVERDUE_PATH
from certwatch.api.auth_access import current_account
from certwatch.api.json_mapping import asset_view_json
from certwatch.api.service_access import current_services
from certwatch.domain.account import Account
from certwatch.service_wiring import AppServices

expiry_router = APIRouter()


@expiry_router.get(ASSETS_DUE_SOON_PATH)
def list_due_soon_assets(
    account: Account = Depends(current_account),
    services: AppServices = Depends(current_services),
) -> list[dict[str, object]]:
    return [
        asset_view_json(asset)
        for asset in services.inventory.list_due_soon_assets(account)
    ]


@expiry_router.get(ASSETS_OVERDUE_PATH)
def list_overdue_assets(
    account: Account = Depends(current_account),
    services: AppServices = Depends(current_services),
) -> list[dict[str, object]]:
    return [
        asset_view_json(asset)
        for asset in services.inventory.list_overdue_assets(account)
    ]
