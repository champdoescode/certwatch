"""Read the signed-in account from a bearer token."""

from fastapi import Depends, Request

from certwatch.api.api_messages import AUTHORIZATION_HEADER, BEARER_PREFIX
from certwatch.api.service_access import current_services
from certwatch.domain.account import Account
from certwatch.domain.auth_errors import LoginRequiredError
from certwatch.service_wiring import AppServices


def current_account(
    request: Request,
    services: AppServices = Depends(current_services),
) -> Account:
    return services.auth.account_for_token(_bearer_token(request))


def current_token(request: Request) -> str:
    return _bearer_token(request)


def _bearer_token(request: Request) -> str:
    header = request.headers.get(AUTHORIZATION_HEADER, "")
    if not header.startswith(BEARER_PREFIX):
        raise LoginRequiredError()
    token = header[len(BEARER_PREFIX) :].strip()
    if token == "":
        raise LoginRequiredError()
    return token
