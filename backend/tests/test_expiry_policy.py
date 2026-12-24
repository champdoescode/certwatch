"""Checks for default expiry classification rules."""

from datetime import date, timedelta

from certwatch.config.settings_keys import DEFAULT_DUE_SOON_DAYS
from certwatch.domain.asset_values import (
    EXPIRY_STATUS_DUE_SOON,
    EXPIRY_STATUS_OK,
    EXPIRY_STATUS_OVERDUE,
)
from certwatch.policies.expiry_policy import DefaultExpiryPolicy

TODAY = date(2026, 12, 24)
SHORTER_DUE_SOON_DAYS = 7
DAYS_OVERDUE = 3
DAYS_REMAINING = 5


def test_default_policy_marks_yesterday_as_overdue() -> None:
    policy = DefaultExpiryPolicy(DEFAULT_DUE_SOON_DAYS)
    expiry_date = TODAY - timedelta(days=1)

    classification = policy.classify(expiry_date, TODAY)

    assert classification.expiry_status == EXPIRY_STATUS_OVERDUE


def test_default_policy_marks_today_as_due_soon() -> None:
    policy = DefaultExpiryPolicy(DEFAULT_DUE_SOON_DAYS)

    classification = policy.classify(TODAY, TODAY)

    assert classification.expiry_status == EXPIRY_STATUS_DUE_SOON


def test_default_policy_marks_the_threshold_day_as_due_soon() -> None:
    policy = DefaultExpiryPolicy(DEFAULT_DUE_SOON_DAYS)
    expiry_date = TODAY + timedelta(days=DEFAULT_DUE_SOON_DAYS)

    classification = policy.classify(expiry_date, TODAY)

    assert classification.expiry_status == EXPIRY_STATUS_DUE_SOON


def test_default_policy_marks_the_day_after_the_threshold_as_ok() -> None:
    policy = DefaultExpiryPolicy(DEFAULT_DUE_SOON_DAYS)
    expiry_date = TODAY + timedelta(days=DEFAULT_DUE_SOON_DAYS + 1)

    classification = policy.classify(expiry_date, TODAY)

    assert classification.expiry_status == EXPIRY_STATUS_OK


def test_default_policy_counts_days_remaining() -> None:
    policy = DefaultExpiryPolicy(DEFAULT_DUE_SOON_DAYS)
    expiry_date = TODAY + timedelta(days=DAYS_REMAINING)

    classification = policy.classify(expiry_date, TODAY)

    assert classification.days_until_expiry == DAYS_REMAINING


def test_default_policy_counts_overdue_days_as_negative() -> None:
    policy = DefaultExpiryPolicy(DEFAULT_DUE_SOON_DAYS)
    expiry_date = TODAY - timedelta(days=DAYS_OVERDUE)

    classification = policy.classify(expiry_date, TODAY)

    assert classification.days_until_expiry == -DAYS_OVERDUE


def test_default_policy_uses_the_configured_threshold() -> None:
    policy = DefaultExpiryPolicy(SHORTER_DUE_SOON_DAYS)
    expiry_date = TODAY + timedelta(days=SHORTER_DUE_SOON_DAYS + 1)

    classification = policy.classify(expiry_date, TODAY)

    assert classification.expiry_status == EXPIRY_STATUS_OK
