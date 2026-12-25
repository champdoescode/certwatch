"""Console actions for summary and list reports."""

from certwatch.console.asset_display import print_listed_assets
from certwatch.console.asset_messages import ENVIRONMENT_PROMPT, OWNERS_HEADING
from certwatch.console.owner_actions import NO_OWNERS_MESSAGE, print_owners
from certwatch.console.prompts import read_owner_id
from certwatch.console.report_messages import (
    BY_ENVIRONMENT_HEADING,
    BY_OWNER_HEADING,
    DUE_SOON_LINE,
    GROUP_COUNT_LINE,
    NO_ENVIRONMENT_ASSETS_MESSAGE,
    NO_OWNER_ASSETS_MESSAGE,
    OK_LINE,
    OVERDUE_LINE,
    TOTAL_ASSETS_LINE,
)
from certwatch.domain.report import AssetSummary, GroupCount
from certwatch.services.owner_service import OwnerService
from certwatch.services.report_service import ReportService


def show_summary_report(reports: ReportService) -> None:
    _print_summary(reports.build_summary())


def show_report_by_owner(owners: OwnerService, reports: ReportService) -> None:
    owner_list = owners.list_owners()
    if not owner_list:
        print(NO_OWNERS_MESSAGE)
        return
    print(OWNERS_HEADING)
    print_owners(owner_list)
    print_listed_assets(
        reports.list_assets_for_owner(read_owner_id()),
        NO_OWNER_ASSETS_MESSAGE,
    )


def show_report_by_environment(reports: ReportService) -> None:
    environment = input(f"{ENVIRONMENT_PROMPT}: ")
    print_listed_assets(
        reports.list_assets_for_environment(environment),
        NO_ENVIRONMENT_ASSETS_MESSAGE,
    )


def _print_summary(summary: AssetSummary) -> None:
    print(TOTAL_ASSETS_LINE.format(total_assets=summary.total_assets))
    print(OVERDUE_LINE.format(overdue_count=summary.overdue_count))
    print(DUE_SOON_LINE.format(due_soon_count=summary.due_soon_count))
    print(OK_LINE.format(ok_count=summary.ok_count))
    print()
    _print_group_counts(BY_ENVIRONMENT_HEADING, summary.counts_by_environment)
    print()
    _print_group_counts(BY_OWNER_HEADING, summary.counts_by_owner)


def _print_group_counts(heading: str, group_counts: tuple[GroupCount, ...]) -> None:
    print(heading)
    for group_count in group_counts:
        print(
            GROUP_COUNT_LINE.format(
                label=group_count.label, count=group_count.count
            )
        )
