"""In-memory fakes for accounts and access tokens."""

from datetime import datetime

from certwatch.domain.account import Account
from certwatch.domain.account_errors import (
    AccessTokenNotFoundError,
    AccountNotFoundError,
    DuplicateAccountEmailError,
)
from certwatch.repositories.access_token_repository import StoredAccessToken
from certwatch.repositories.account_mapping import StoredAccount

TEST_ADMIN_EMAIL = "admin@example.com"
TEST_ADMIN_PASSWORD = "admin-pass"
TEST_ADMIN_NAME = "CertWatch Admin"
TEST_OWNER_PASSWORD = "owner-pass"
TEST_TOKEN_HOURS = 8


class InMemoryAccountRepository:
    def __init__(self) -> None:
        self._accounts: list[StoredAccount] = []
        self._next_id = 1

    def add(
        self,
        email: str,
        password_hash: str,
        role: str,
        owner_id: int | None,
        display_name: str,
    ) -> Account:
        if self.email_exists(email):
            raise DuplicateAccountEmailError(email)
        account = Account(
            id=self._next_id,
            email=email,
            role=role,
            owner_id=owner_id,
            is_active=True,
            display_name=display_name,
        )
        self._accounts.append(
            StoredAccount(account=account, password_hash=password_hash)
        )
        self._next_id += 1
        return account

    def get_stored_by_email(self, email: str) -> StoredAccount:
        for stored in self._accounts:
            if stored.account.email == email:
                return stored
        raise AccountNotFoundError(email)

    def get_by_id(self, account_id: int) -> Account:
        for stored in self._accounts:
            if stored.account.id == account_id:
                return stored.account
        raise AccountNotFoundError(str(account_id))

    def email_exists(self, email: str) -> bool:
        return any(stored.account.email == email for stored in self._accounts)


class InMemoryAccessTokenRepository:
    def __init__(self) -> None:
        self._tokens: list[StoredAccessToken] = []
        self._next_id = 1

    def add(
        self, account_id: int, token_hash: str, expires_at: datetime
    ) -> StoredAccessToken:
        stored = StoredAccessToken(
            token_id=self._next_id,
            account_id=account_id,
            token_hash=token_hash,
            expires_at=expires_at,
        )
        self._tokens.append(stored)
        self._next_id += 1
        return stored

    def get_by_hash(self, token_hash: str) -> StoredAccessToken:
        for stored in self._tokens:
            if stored.token_hash == token_hash:
                return stored
        raise AccessTokenNotFoundError()

    def delete_by_hash(self, token_hash: str) -> None:
        self._tokens = [
            stored for stored in self._tokens if stored.token_hash != token_hash
        ]
