"""Console action for the asset summary report."""

from certwatch.console.report_messages import (
    BY_ENVIRONMENT_HEADING,
    BY_OWNER_HEADING,
    DUE_SOON_LINE,
    GROUP_COUNT_LINE,
    OK_LINE,
    OVERDUE_LINE,
    TOTAL_ASSETS_LINE,
)
from certwatch.domain.report import AssetSummary, GroupCount
from certwatch.services.report_service import ReportService


def show_summary_report(reports: ReportService) -> None:
    _print_summary(reports.build_summary())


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
