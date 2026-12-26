"""HTTP routes for login, logout, and the current account."""

from fastapi import APIRouter, Depends

from certwatch.api.api_messages import AUTH_LOGIN_PATH, AUTH_LOGOUT_PATH, AUTH_ME_PATH
from certwatch.api.auth_access import current_account, current_token
from certwatch.api.json_mapping import account_json, login_json
from certwatch.api.request_models import LoginRequest
from certwatch.api.service_access import current_services
from certwatch.domain.account import Account
from certwatch.service_wiring import AppServices

auth_router = APIRouter()


@auth_router.post(AUTH_LOGIN_PATH)
def login(
    payload: LoginRequest,
    services: AppServices = Depends(current_services),
) -> dict[str, object]:
    return login_json(services.auth.login(payload.email, payload.password))


@auth_router.post(AUTH_LOGOUT_PATH)
def logout(
    token: str = Depends(current_token),
    services: AppServices = Depends(current_services),
) -> dict[str, str]:
    services.auth.logout(token)
    return {"status": "signed_out"}


@auth_router.get(AUTH_ME_PATH)
def current_user(
    account: Account = Depends(current_account),
) -> dict[str, object]:
    return account_json(account)
