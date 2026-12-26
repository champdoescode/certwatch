"""Login, token issue, token check, and account creation."""

from datetime import timedelta
from typing import Protocol

from certwatch.clock import Clock
from certwatch.domain.account import Account, IssuedToken
from certwatch.domain.account_errors import (
    AccessTokenNotFoundError,
    AccountNotFoundError,
)
from certwatch.domain.auth_errors import (
    AccountValidationError,
    EmployeeLoginUnavailableError,
    InactiveAccountError,
    InvalidCredentialsError,
    LoginRequiredError,
    TokenExpiredError,
)
from certwatch.domain.owner import Owner
from certwatch.domain.roles import ROLE_ADMIN, ROLE_EMPLOYEE, ROLE_OWNER
from certwatch.repositories.access_token_repository import StoredAccessToken
from certwatch.repositories.account_mapping import StoredAccount
from certwatch.services.auth_messages import (
    EMPTY_PASSWORD,
    INVALID_ACCOUNT_EMAIL,
    MINIMUM_PASSWORD_LENGTH,
    SHORT_PASSWORD,
)
from certwatch.services.owner_service import EMAIL_PATTERN
from certwatch.services.password_hash import hash_password, password_matches
from certwatch.services.token_secret import hash_access_token, new_access_token


class AccountStore(Protocol):
    def add(
        self,
        email: str,
        password_hash: str,
        role: str,
        owner_id: int | None,
        display_name: str,
    ) -> Account: ...

    def get_stored_by_email(self, email: str) -> StoredAccount: ...

    def get_by_id(self, account_id: int) -> Account: ...

    def email_exists(self, email: str) -> bool: ...


class AccessTokenStore(Protocol):
    def add(
        self, account_id: int, token_hash: str, expires_at
    ) -> StoredAccessToken: ...

    def get_by_hash(self, token_hash: str) -> StoredAccessToken: ...

    def delete_by_hash(self, token_hash: str) -> None: ...


class AuthService:
    def __init__(
        self,
        accounts: AccountStore,
        tokens: AccessTokenStore,
        clock: Clock,
        token_hours: int,
    ) -> None:
        self._accounts = accounts
        self._tokens = tokens
        self._clock = clock
        self._token_hours = token_hours

    def login(self, email: str, password: str) -> IssuedToken:
        stored = self._stored_account(email)
        self._require_password(password, stored.password_hash)
        self._require_active_login(stored.account)
        return self._issue_token(stored.account)

    def account_for_token(self, token: str) -> Account:
        if token.strip() == "":
            raise LoginRequiredError()
        stored_token = self._stored_token(token)
        self._require_unexpired(stored_token)
        account = self._accounts.get_by_id(stored_token.account_id)
        self._require_active_login(account)
        return account

    def logout(self, token: str) -> None:
        if token.strip() == "":
            raise LoginRequiredError()
        self._tokens.delete_by_hash(hash_access_token(token))

    def add_owner_account(self, owner: Owner, password: str) -> Account:
        cleaned_password = _require_password_text(password)
        return self._accounts.add(
            owner.email,
            hash_password(cleaned_password),
            ROLE_OWNER,
            owner.id,
            owner.name,
        )

    def ensure_admin_account(
        self, email: str, password: str, display_name: str
    ) -> None:
        cleaned_email = _require_account_email(email)
        if self._accounts.email_exists(cleaned_email):
            return
        cleaned_password = _require_password_text(password)
        self._accounts.add(
            cleaned_email,
            hash_password(cleaned_password),
            ROLE_ADMIN,
            None,
            display_name,
        )

    def _stored_account(self, email: str) -> StoredAccount:
        cleaned_email = email.strip().lower()
        try:
            return self._accounts.get_stored_by_email(cleaned_email)
        except AccountNotFoundError as error:
            raise InvalidCredentialsError() from error

    def _require_password(self, password: str, stored_hash: str) -> None:
        if password_matches(password, stored_hash):
            return
        raise InvalidCredentialsError()

    def _require_active_login(self, account: Account) -> None:
        if not account.is_active:
            raise InactiveAccountError()
        if account.role == ROLE_EMPLOYEE:
            raise EmployeeLoginUnavailableError()

    def _issue_token(self, account: Account) -> IssuedToken:
        token = new_access_token()
        expires_at = self._clock.now() + timedelta(hours=self._token_hours)
        self._tokens.add(account.id, hash_access_token(token), expires_at)
        return IssuedToken(token=token, expires_at=expires_at, account=account)

    def _stored_token(self, token: str) -> StoredAccessToken:
        try:
            return self._tokens.get_by_hash(hash_access_token(token))
        except AccessTokenNotFoundError as error:
            raise LoginRequiredError() from error

    def _require_unexpired(self, stored_token: StoredAccessToken) -> None:
        if stored_token.expires_at > self._clock.now():
            return
        self._tokens.delete_by_hash(stored_token.token_hash)
        raise TokenExpiredError()


def _require_password_text(password: str) -> str:
    if password.strip() == "":
        raise AccountValidationError(EMPTY_PASSWORD)
    if len(password) < MINIMUM_PASSWORD_LENGTH:
        raise AccountValidationError(SHORT_PASSWORD)
    return password


def _require_account_email(email: str) -> str:
    cleaned_email = email.strip().lower()
    if EMAIL_PATTERN.fullmatch(cleaned_email) is None:
        raise AccountValidationError(INVALID_ACCOUNT_EMAIL)
    return cleaned_email
