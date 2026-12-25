"""Renewal domain models."""

from dataclasses import dataclass


@dataclass(frozen=True)
class RenewalRequest:
    asset_id: int
    new_expiry_date: str
    note: str = ""


@dataclass(frozen=True)
class NewRenewal:
    asset_id: int
    old_expiry_date: str
    new_expiry_date: str
    renewed_on: str
    note: str = ""


@dataclass(frozen=True)
class Renewal:
    id: int
    asset_id: int
    old_expiry_date: str
    new_expiry_date: str
    renewed_on: str
    note: str
