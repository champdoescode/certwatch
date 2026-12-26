"""HTTP routes for asset add, list, view, update, and owner reassignment."""

from http import HTTPStatus

from fastapi import APIRouter, Depends

from certwatch.api.api_messages import ASSET_OWNER_PATH, ASSET_PATH, ASSETS_PATH
from certwatch.api.auth_access import current_account
from certwatch.api.json_mapping import asset_view_json
from certwatch.api.request_models import (
    AssetWriteRequest,
    OwnerReassignRequest,
    asset_update_from_request,
    new_asset_from_request,
)
from certwatch.api.service_access import current_services
from certwatch.domain.account import Account
from certwatch.service_wiring import AppServices

asset_router = APIRouter()


@asset_router.post(ASSETS_PATH, status_code=HTTPStatus.CREATED)
def add_asset(
    payload: AssetWriteRequest,
    account: Account = Depends(current_account),
    services: AppServices = Depends(current_services),
) -> dict[str, object]:
    new_asset = new_asset_from_request(payload)
    services.projects.require_visible_project(account, new_asset.project_id)
    saved_asset = services.assets.add_asset(new_asset)
    return asset_view_json(services.inventory.get_asset(account, saved_asset.id))


@asset_router.get(ASSETS_PATH)
def list_assets(
    account: Account = Depends(current_account),
    services: AppServices = Depends(current_services),
) -> list[dict[str, object]]:
    return [
        asset_view_json(asset)
        for asset in services.inventory.list_assets(account)
    ]


@asset_router.get(ASSET_PATH)
def view_asset(
    asset_id: int,
    account: Account = Depends(current_account),
    services: AppServices = Depends(current_services),
) -> dict[str, object]:
    return asset_view_json(services.inventory.get_asset(account, asset_id))


@asset_router.put(ASSET_PATH)
def update_asset(
    asset_id: int,
    payload: AssetWriteRequest,
    account: Account = Depends(current_account),
    services: AppServices = Depends(current_services),
) -> dict[str, object]:
    services.inventory.get_asset(account, asset_id)
    asset_update = asset_update_from_request(payload)
    services.projects.require_visible_project(account, asset_update.project_id)
    services.assets.update_asset(asset_id, asset_update)
    return asset_view_json(services.inventory.get_asset(account, asset_id))


@asset_router.put(ASSET_OWNER_PATH)
def reassign_owner(
    asset_id: int,
    payload: OwnerReassignRequest,
    account: Account = Depends(current_account),
    services: AppServices = Depends(current_services),
) -> dict[str, object]:
    services.inventory.get_asset(account, asset_id)
    services.assets.reassign_owner(asset_id, payload.owner_id)
    return asset_view_json(services.inventory.get_asset(account, asset_id))
