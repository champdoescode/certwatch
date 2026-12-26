"""Domain errors for login and access checks."""

from certwatch.errors import CertWatchError

INVALID_CREDENTIALS = "Invalid email or password."
LOGIN_REQUIRED = "Sign in to continue."
ACCESS_DENIED = "You cannot access that record."
EMPLOYEE_LOGIN_UNAVAILABLE = "Employee login is not available yet."
INACTIVE_ACCOUNT = "This account is inactive."
TOKEN_EXPIRED = "Login token has expired. Sign in again."


class InvalidCredentialsError(CertWatchError):
    """Raised when login email or password is wrong."""

    def __init__(self) -> None:
        super().__init__(INVALID_CREDENTIALS)


class LoginRequiredError(CertWatchError):
    """Raised when a route needs a signed-in account."""

    def __init__(self) -> None:
        super().__init__(LOGIN_REQUIRED)


class AccessDeniedError(CertWatchError):
    """Raised when the signed-in account cannot use a record."""

    def __init__(self) -> None:
        super().__init__(ACCESS_DENIED)


class EmployeeLoginUnavailableError(CertWatchError):
    """Raised when an employee account tries to sign in."""

    def __init__(self) -> None:
        super().__init__(EMPLOYEE_LOGIN_UNAVAILABLE)


class InactiveAccountError(CertWatchError):
    """Raised when a deactivated account tries to sign in."""

    def __init__(self) -> None:
        super().__init__(INACTIVE_ACCOUNT)


class TokenExpiredError(CertWatchError):
    """Raised when a login token is past its expiry time."""

    def __init__(self) -> None:
        super().__init__(TOKEN_EXPIRED)


class AccountValidationError(CertWatchError):
    """Raised when account input fails validation."""
