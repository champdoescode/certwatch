"""Read the shared application services from a request."""

from fastapi import Request

from certwatch.service_wiring import AppServices


def current_services(request: Request) -> AppServices:
    return request.app.state.services
