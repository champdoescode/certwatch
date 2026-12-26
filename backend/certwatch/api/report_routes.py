"""HTTP routes for summary, owner, and environment reports."""

from fastapi import APIRouter, Depends

from certwatch.api.api_messages import (
    REPORTS_ENVIRONMENT_PATH,
    REPORTS_OWNER_PATH,
    REPORTS_SUMMARY_PATH,
)
from certwatch.api.json_mapping import asset_view_json, summary_json
from certwatch.api.service_access import current_services
from certwatch.service_wiring import AppServices

report_router = APIRouter()


@report_router.get(REPORTS_SUMMARY_PATH)
def summary_report(
    services: AppServices = Depends(current_services),
) -> dict[str, object]:
    return summary_json(services.reports.build_summary())


@report_router.get(REPORTS_OWNER_PATH)
def report_by_owner(
    owner_id: int,
    services: AppServices = Depends(current_services),
) -> list[dict[str, object]]:
    return [
        asset_view_json(asset)
        for asset in services.reports.list_assets_for_owner(owner_id)
    ]


@report_router.get(REPORTS_ENVIRONMENT_PATH)
def report_by_environment(
    environment: str,
    services: AppServices = Depends(current_services),
) -> list[dict[str, object]]:
    return [
        asset_view_json(asset)
        for asset in services.reports.list_assets_for_environment(environment)
    ]
