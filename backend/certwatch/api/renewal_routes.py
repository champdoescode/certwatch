"""HTTP routes for asset renewal and renewal history."""

from http import HTTPStatus

from fastapi import APIRouter, Depends

from certwatch.api.api_messages import ASSET_RENEWALS_PATH
from certwatch.api.auth_access import current_account
from certwatch.api.json_mapping import renewal_json
from certwatch.api.request_models import (
    RenewalCreateRequest,
    renewal_request_from,
)
from certwatch.api.service_access import current_services
from certwatch.domain.account import Account
from certwatch.domain.renewal import Renewal
from certwatch.service_wiring import AppServices

renewal_router = APIRouter()


@renewal_router.post(ASSET_RENEWALS_PATH, status_code=HTTPStatus.CREATED)
def renew_asset(
    asset_id: int,
    payload: RenewalCreateRequest,
    account: Account = Depends(current_account),
    services: AppServices = Depends(current_services),
) -> dict[str, object]:
    services.inventory.get_asset(account, asset_id)
    services.renewals.renew_asset(renewal_request_from(asset_id, payload))
    history = services.renewals.list_renewal_history(asset_id)
    return renewal_json(_latest_renewal(history))


@renewal_router.get(ASSET_RENEWALS_PATH)
def list_renewal_history(
    asset_id: int,
    account: Account = Depends(current_account),
    services: AppServices = Depends(current_services),
) -> list[dict[str, object]]:
    services.inventory.get_asset(account, asset_id)
    return [
        renewal_json(renewal)
        for renewal in services.renewals.list_renewal_history(asset_id)
    ]


def _latest_renewal(history: list[Renewal]) -> Renewal:
    return history[-1]
