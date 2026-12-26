"""Signed-in account and issued login token."""

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Account:
    id: int
    email: str
    role: str
    owner_id: int | None
    is_active: bool
    display_name: str


@dataclass(frozen=True)
class IssuedToken:
    token: str
    expires_at: datetime
    account: Account
