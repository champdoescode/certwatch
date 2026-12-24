"""Console text for days remaining or overdue."""

from certwatch.console.asset_messages import (
    DAYS_OVERDUE_SUFFIX,
    DAYS_REMAINING_SUFFIX,
    DUE_TODAY_MESSAGE,
    ONE_DAY_OVERDUE,
    ONE_DAY_REMAINING,
)

SINGLE_DAY = 1


def expiry_timing_text(days_until_expiry: int) -> str:
    if days_until_expiry < 0:
        return _overdue_text(-days_until_expiry)
    if days_until_expiry == 0:
        return DUE_TODAY_MESSAGE
    return _remaining_text(days_until_expiry)


def _overdue_text(days_overdue: int) -> str:
    if days_overdue == SINGLE_DAY:
        return ONE_DAY_OVERDUE
    return f"{days_overdue} {DAYS_OVERDUE_SUFFIX}"


def _remaining_text(days_remaining: int) -> str:
    if days_remaining == SINGLE_DAY:
        return ONE_DAY_REMAINING
    return f"{days_remaining} {DAYS_REMAINING_SUFFIX}"
