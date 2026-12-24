"""Expiry classification policy."""

from datetime import date, timedelta
from typing import Protocol

from certwatch.domain.asset_values import (
    EXPIRY_STATUS_DUE_SOON,
    EXPIRY_STATUS_OK,
    EXPIRY_STATUS_OVERDUE,
)
from certwatch.domain.expiry import ExpiryClassification


class ExpiryPolicy(Protocol):
    def classify(self, expiry_date: date, today: date) -> ExpiryClassification: ...


class DefaultExpiryPolicy:
    def __init__(self, due_soon_days: int) -> None:
        self._due_soon_days = due_soon_days

    def classify(self, expiry_date: date, today: date) -> ExpiryClassification:
        return ExpiryClassification(
            expiry_status=self._expiry_status(expiry_date, today),
            days_until_expiry=(expiry_date - today).days,
        )

    def _expiry_status(self, expiry_date: date, today: date) -> str:
        if expiry_date < today:
            return EXPIRY_STATUS_OVERDUE
        due_soon_limit = today + timedelta(days=self._due_soon_days)
        if expiry_date <= due_soon_limit:
            return EXPIRY_STATUS_DUE_SOON
        return EXPIRY_STATUS_OK
