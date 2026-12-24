"""Computed expiry classification for an asset."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ExpiryClassification:
    expiry_status: str
    days_until_expiry: int
