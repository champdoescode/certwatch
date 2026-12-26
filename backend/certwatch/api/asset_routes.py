"""HTTP routes for asset add, list, view, update, and owner reassignment."""

from http import HTTPStatus

from fastapi import APIRouter, Depends

from certwatch.api.api_messages import ASSET_OWNER_PATH, ASSET_PATH, ASSETS_PATH
from certwatch.api.json_mapping import asset_view_json
from certwatch.api.request_models import (
    AssetWriteRequest,
    OwnerReassignRequest,
    asset_update_from_request,
    new_asset_from_request,
)
from certwatch.api.service_access import current_services
from certwatch.service_wiring import AppServices

asset_router = APIRouter()


@asset_router.post(ASSETS_PATH, status_code=HTTPStatus.CREATED)
def add_asset(
    payload: AssetWriteRequest,
    services: AppServices = Depends(current_services),
) -> dict[str, object]:
    saved_asset = services.assets.add_asset(new_asset_from_request(payload))
    return asset_view_json(services.assets.get_asset(saved_asset.id))


@asset_router.get(ASSETS_PATH)
def list_assets(
    services: AppServices = Depends(current_services),
) -> list[dict[str, object]]:
    return [
        asset_view_json(asset) for asset in services.assets.list_assets()
    ]


@asset_router.get(ASSET_PATH)
def view_asset(
    asset_id: int,
    services: AppServices = Depends(current_services),
) -> dict[str, object]:
    return asset_view_json(services.assets.get_asset(asset_id))


@asset_router.put(ASSET_PATH)
def update_asset(
    asset_id: int,
    payload: AssetWriteRequest,
    services: AppServices = Depends(current_services),
) -> dict[str, object]:
    services.assets.update_asset(
        asset_id, asset_update_from_request(payload)
    )
    return asset_view_json(services.assets.get_asset(asset_id))


@asset_router.put(ASSET_OWNER_PATH)
def reassign_owner(
    asset_id: int,
    payload: OwnerReassignRequest,
    services: AppServices = Depends(current_services),
) -> dict[str, object]:
    services.assets.reassign_owner(asset_id, payload.owner_id)
    return asset_view_json(services.assets.get_asset(asset_id))
