"""Sample owners, assets, and one renewal for local demos."""

from dataclasses import dataclass

from certwatch.domain.asset_values import (
    ASSET_TYPE_API_TOKEN,
    ASSET_TYPE_CERTIFICATE,
    ASSET_TYPE_CLIENT_SECRET,
    ENVIRONMENT_DEV,
    ENVIRONMENT_PROD,
    ENVIRONMENT_QA,
)

ALICE_NAME = "Alice Platform"
ALICE_EMAIL = "alice@example.com"
BOB_NAME = "Bob Security"
BOB_EMAIL = "bob@example.com"
CARA_NAME = "Cara Payments"
CARA_EMAIL = "cara@example.com"
DANA_NAME = "Dana Infra"
DANA_EMAIL = "dana@example.com"
EVAN_NAME = "Evan Oncall"
EVAN_EMAIL = "evan@example.com"

API_COMPANY_TLS_NAME = "api.company.com TLS"
EDGE_GATEWAY_SECRET_NAME = "edge-gateway client secret"
CHECKOUT_TLS_NAME = "checkout.company.com TLS"
GITHUB_DEPLOY_TOKEN_NAME = "GitHub Actions deploy token"
PAYMENT_GATEWAY_SECRET_NAME = "Payment gateway client secret"
STAGING_TLS_NAME = "staging.internal TLS"
PARTNER_API_SECRET_NAME = "partner-api client secret"
QA_NOTIFY_TOKEN_NAME = "qa notify token"
DOCS_TLS_NAME = "docs.internal TLS"
LOCAL_DEV_TOKEN_NAME = "local-dev api token"

EDGE_GATEWAY_SERVICE = "edge-gateway"
CHECKOUT_API_SERVICE = "checkout-api"
CI_CD_SERVICE = "ci-cd"
PAYMENTS_API_SERVICE = "payments-api"
STAGING_PORTAL_SERVICE = "staging-portal"
PARTNER_SYNC_SERVICE = "partner-sync"
NOTIFY_WORKER_SERVICE = "notify-worker"
DOCS_PORTAL_SERVICE = "docs-portal"
LOCAL_TOOLS_SERVICE = "local-tools"

ROTATE_BEFORE_FRIDAY_NOTE = "rotate before Friday release"
ROTATE_IMMEDIATELY_NOTE = "rotate immediately"
QUARTERLY_ROTATION_NOTE = "quarterly rotation"
EXPIRES_TODAY_NOTE = "expires today"
DUE_SOON_WINDOW_NOTE = "last day of due-soon window"
FIRST_OK_DAY_NOTE = "first OK day after the window"
PAYMENTS_REVIEW_NOTE = "rotated after payments review"

EXPIRES_TODAY_OFFSET = 0
DUE_SOON_IN_FIVE_DAYS = 5
DUE_SOON_IN_EIGHT_DAYS = 8
DUE_SOON_IN_TWELVE_DAYS = 12
DUE_SOON_WINDOW_LAST_DAY = 14
OK_JUST_AFTER_WINDOW = 15
OK_IN_FORTY_DAYS = 40
OK_IN_SIXTY_DAYS = 60
OVERDUE_BY_THREE_DAYS = -3
OVERDUE_BY_TEN_DAYS = -10
OVERDUE_BY_TWENTY_DAYS = -20


@dataclass(frozen=True)
class DemoOwner:
    name: str
    email: str


DEMO_OWNER_PASSWORD = "certwatch"


@dataclass(frozen=True)
class DemoAsset:
    name: str
    asset_type: str
    environment: str
    expiry_offset_days: int
    owner_email: str
    service_name: str
    notes: str = ""

    @property
    def project_name(self) -> str:
        return self.service_name


@dataclass(frozen=True)
class DemoRenewal:
    asset_name: str
    old_expiry_offset_days: int
    new_expiry_offset_days: int
    note: str


DEMO_OWNERS = (
    DemoOwner(ALICE_NAME, ALICE_EMAIL),
    DemoOwner(BOB_NAME, BOB_EMAIL),
    DemoOwner(CARA_NAME, CARA_EMAIL),
    DemoOwner(DANA_NAME, DANA_EMAIL),
    DemoOwner(EVAN_NAME, EVAN_EMAIL),
)

DEMO_ASSETS = (
    DemoAsset(
        name=API_COMPANY_TLS_NAME,
        asset_type=ASSET_TYPE_CERTIFICATE,
        environment=ENVIRONMENT_PROD,
        expiry_offset_days=DUE_SOON_IN_TWELVE_DAYS,
        owner_email=ALICE_EMAIL,
        service_name=EDGE_GATEWAY_SERVICE,
        notes=ROTATE_BEFORE_FRIDAY_NOTE,
    ),
    DemoAsset(
        name=EDGE_GATEWAY_SECRET_NAME,
        asset_type=ASSET_TYPE_CLIENT_SECRET,
        environment=ENVIRONMENT_DEV,
        expiry_offset_days=DUE_SOON_IN_EIGHT_DAYS,
        owner_email=ALICE_EMAIL,
        service_name=EDGE_GATEWAY_SERVICE,
    ),
    DemoAsset(
        name=CHECKOUT_TLS_NAME,
        asset_type=ASSET_TYPE_CERTIFICATE,
        environment=ENVIRONMENT_PROD,
        expiry_offset_days=EXPIRES_TODAY_OFFSET,
        owner_email=CARA_EMAIL,
        service_name=CHECKOUT_API_SERVICE,
        notes=EXPIRES_TODAY_NOTE,
    ),
    DemoAsset(
        name=GITHUB_DEPLOY_TOKEN_NAME,
        asset_type=ASSET_TYPE_API_TOKEN,
        environment=ENVIRONMENT_PROD,
        expiry_offset_days=OVERDUE_BY_THREE_DAYS,
        owner_email=BOB_EMAIL,
        service_name=CI_CD_SERVICE,
        notes=ROTATE_IMMEDIATELY_NOTE,
    ),
    DemoAsset(
        name=PAYMENT_GATEWAY_SECRET_NAME,
        asset_type=ASSET_TYPE_CLIENT_SECRET,
        environment=ENVIRONMENT_PROD,
        expiry_offset_days=OK_IN_FORTY_DAYS,
        owner_email=CARA_EMAIL,
        service_name=PAYMENTS_API_SERVICE,
        notes=QUARTERLY_ROTATION_NOTE,
    ),
    DemoAsset(
        name=STAGING_TLS_NAME,
        asset_type=ASSET_TYPE_CERTIFICATE,
        environment=ENVIRONMENT_QA,
        expiry_offset_days=DUE_SOON_IN_FIVE_DAYS,
        owner_email=ALICE_EMAIL,
        service_name=STAGING_PORTAL_SERVICE,
    ),
    DemoAsset(
        name=PARTNER_API_SECRET_NAME,
        asset_type=ASSET_TYPE_CLIENT_SECRET,
        environment=ENVIRONMENT_QA,
        expiry_offset_days=DUE_SOON_WINDOW_LAST_DAY,
        owner_email=BOB_EMAIL,
        service_name=PARTNER_SYNC_SERVICE,
        notes=DUE_SOON_WINDOW_NOTE,
    ),
    DemoAsset(
        name=QA_NOTIFY_TOKEN_NAME,
        asset_type=ASSET_TYPE_API_TOKEN,
        environment=ENVIRONMENT_QA,
        expiry_offset_days=OK_IN_SIXTY_DAYS,
        owner_email=BOB_EMAIL,
        service_name=NOTIFY_WORKER_SERVICE,
    ),
    DemoAsset(
        name=DOCS_TLS_NAME,
        asset_type=ASSET_TYPE_CERTIFICATE,
        environment=ENVIRONMENT_DEV,
        expiry_offset_days=OK_JUST_AFTER_WINDOW,
        owner_email=DANA_EMAIL,
        service_name=DOCS_PORTAL_SERVICE,
        notes=FIRST_OK_DAY_NOTE,
    ),
    DemoAsset(
        name=LOCAL_DEV_TOKEN_NAME,
        asset_type=ASSET_TYPE_API_TOKEN,
        environment=ENVIRONMENT_DEV,
        expiry_offset_days=OVERDUE_BY_TEN_DAYS,
        owner_email=DANA_EMAIL,
        service_name=LOCAL_TOOLS_SERVICE,
    ),
)

DEMO_RENEWALS = (
    DemoRenewal(
        asset_name=PAYMENT_GATEWAY_SECRET_NAME,
        old_expiry_offset_days=OVERDUE_BY_TWENTY_DAYS,
        new_expiry_offset_days=OK_IN_FORTY_DAYS,
        note=PAYMENTS_REVIEW_NOTE,
    ),
)
