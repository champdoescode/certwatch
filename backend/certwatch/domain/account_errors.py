"""Domain errors for account lookup."""

from certwatch.errors import CertWatchError


class AccountNotFoundError(CertWatchError):
    """Raised when an account id or email is not registered."""

    def __init__(self, account_key: str) -> None:
        super().__init__(f"Account not found: {account_key}")
        self.account_key = account_key


class DuplicateAccountEmailError(CertWatchError):
    """Raised when an account email is already registered."""

    def __init__(self, email: str) -> None:
        super().__init__(f"Account email already exists: {email}")
        self.email = email


class AccessTokenNotFoundError(CertWatchError):
    """Raised when a login token is missing or already revoked."""

    def __init__(self) -> None:
        super().__init__("Login token is missing or no longer valid.")
