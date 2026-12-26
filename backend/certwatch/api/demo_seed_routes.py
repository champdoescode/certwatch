"""HTTP route for loading sample demo data."""

from http import HTTPStatus

from fastapi import APIRouter, Depends

from certwatch.api.api_messages import DEMO_SEED_PATH
from certwatch.api.auth_access import current_account
from certwatch.api.json_mapping import demo_seed_json
from certwatch.api.service_access import current_services
from certwatch.domain.account import Account
from certwatch.service_wiring import AppServices

demo_seed_router = APIRouter()


@demo_seed_router.post(DEMO_SEED_PATH, status_code=HTTPStatus.CREATED)
def load_demo_data(
    account: Account = Depends(current_account),
    services: AppServices = Depends(current_services),
) -> dict[str, object]:
    services.inventory.require_admin(account)
    return demo_seed_json(services.demo_seed.load_demo_data())
