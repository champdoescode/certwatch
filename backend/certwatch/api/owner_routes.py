"""HTTP routes for owner add and list."""

from http import HTTPStatus

from fastapi import APIRouter, Depends

from certwatch.api.api_messages import OWNERS_PATH
from certwatch.api.auth_access import current_account
from certwatch.api.json_mapping import owner_json
from certwatch.api.request_models import OwnerCreateRequest
from certwatch.api.service_access import current_services
from certwatch.domain.account import Account
from certwatch.service_wiring import AppServices

owner_router = APIRouter()


@owner_router.post(OWNERS_PATH, status_code=HTTPStatus.CREATED)
def add_owner(
    payload: OwnerCreateRequest,
    account: Account = Depends(current_account),
    services: AppServices = Depends(current_services),
) -> dict[str, object]:
    services.inventory.require_admin(account)
    owner = services.owners.add_owner(payload.name, payload.email)
    services.auth.add_owner_account(owner, payload.password)
    return owner_json(owner)


@owner_router.get(OWNERS_PATH)
def list_owners(
    account: Account = Depends(current_account),
    services: AppServices = Depends(current_services),
) -> list[dict[str, object]]:
    return [owner_json(owner) for owner in services.owners.list_owners()]
