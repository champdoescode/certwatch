# CertWatch — Certificate & Token Expiry Tracker

## PROJECT DESCRIPTION

CertWatch is a console-based application (Python + PostgreSQL) designed to help software and IT teams track certificates, API tokens, and client secrets before they expire — with clear ownership, environment visibility, and renewal history.

The system addresses common real-world operational challenges such as:

- Certificates and tokens expiring without advance warning
- Ownership details scattered across spreadsheets, chat messages, and personal notes
- Uncertainty about which environment (dev / qa / prod) is affected
- Late discovery of expiry only after an outage, failed deployment, or broken integration
- No simple view of what is due soon versus already overdue
- Renewal history that is missing or hard to reconstruct

The application acts as a centralized expiry and ownership layer. It does **not** store secret values and does **not** perform live token validation. It tracks **metadata only** (name, type, environment, owner, expiry date, service, notes) so teams can plan renewals before something breaks.

This project is intentionally designed to demonstrate real-world engineering concepts involving:

- Relational data modeling (owners, assets, renewals)
- Rule-based due / overdue classification
- Layered, extensible architecture
- Clean code practices
- Optional future integration with cloud secret stores (e.g. Azure Key Vault) for metadata sync

---

## BUSINESS PROBLEM STATEMENT

In software teams, certificates, API tokens, and client secrets expire on fixed dates, but ownership and expiry details are usually tracked in spreadsheets, chat messages, or personal notes. Because there is no centralized system, teams often discover expiry only after an outage, failed deployment, or broken integration.

People who manage technical credentials frequently face issues such as:

1. Expiry dates live in multiple places and get outdated quickly
2. It is unclear who owns a certificate, token, or client secret
3. Teams cannot see which assets are already overdue
4. Assets due within the next few days are not highlighted early enough
5. Environment impact (prod vs qa vs dev) is not obvious at a glance
6. Renewal is done, but the old expiry and renewal note are not recorded
7. Ownership changes after team moves, but the tracker is never updated
8. Secret values should never be stored in a side tool, so teams avoid using informal trackers

This application solves these problems by providing a simple console tracker for expiry metadata, ownership, due/overdue visibility, renewal logging, and basic reporting — without storing any secret values.

---

## USER ROLES

### 1. Operator (Primary User)

The IT / platform / security team member who maintains the expiry register. Version 1 is a single-operator console app and does not include login; authentication is planned as future scope.

**Permissions**

- Register and manage owners
- Register and update asset metadata (no secret values)
- View assets that are due soon or overdue
- Renew an asset and record the new expiry
- Reassign ownership
- Load demo data for local testing
- Generate summary reports by owner and environment

---

## APPLICATION MODULES

| Module | Description |
|---|---|
| Owner Management | Register and list people/teams responsible for assets |
| Asset Registry | Maintain certificate / API token / client secret metadata |
| Expiry Classification Engine | Mark assets as OK, due soon, or overdue based on rules |
| Renewal Management | Record old expiry, new expiry, renewed-on date, and note |
| Ownership Reassignment | Move an asset to a different owner |
| Reporting & Summary | Show counts and lists by owner, environment, and expiry status |
| Demo Seed | Load sample owners and assets for local demos |
| Data Access Layer | Persist data in PostgreSQL through repository modules |

---

## APPLICATION FLOW

### Application Launch Flow

1. Operator launches the application (`python main.py` / equivalent)
2. System initializes the PostgreSQL database and tables if needed
3. Console menu is displayed
4. Operator chooses an action by number
5. Exit option closes the application gracefully

### Owner Management Flow

1. Operator chooses Add Owner
2. Enters:
   - Name
   - Email
3. System validates:
   - Name is not empty
   - Email is unique and valid format
4. Owner is saved and confirmation is shown

### Asset Registration Flow

1. Operator chooses Add Asset
2. Enters:
   - Name
   - Asset type (`certificate` / `api_token` / `client_secret`)
   - Environment (`dev` / `qa` / `prod`)
   - Expiry date (`YYYY-MM-DD`)
   - Owner
   - Service name
   - Optional notes (**no secret values**)
3. System validates asset rules
4. Asset is saved with lifecycle status `active`
5. Confirmation is shown

### Due / Overdue Review Flow

1. Operator chooses Due Soon or Overdue view
2. System loads assets with lifecycle status `active` (MVP creates all assets as `active`; deactivate is future scope)
3. Expiry Classification Engine applies threshold rules and computes expiry status
4. Matching assets are displayed with:
   - Name
   - Type
   - Environment
   - Owner
   - Expiry date
   - Days remaining / days overdue
   - Expiry status (`OK` / `DUE_SOON` / `OVERDUE`)

### Renewal Flow

1. Operator selects Renew Asset
2. Chooses the asset
3. Enters new expiry date and optional note
4. System:
   - Stores old expiry and new expiry in `renewals`
   - Updates the asset’s current expiry date
   - Records renewed-on date
5. Confirmation and updated expiry status are shown

### Reassignment Flow

1. Operator selects Reassign Ownership
2. Chooses asset and new owner
3. System validates that the owner exists
4. Asset `owner_id` is updated to the new owner
5. Confirmation is shown (renewal history is unchanged; ownership-change audit log is future scope)

### Reporting Flow

1. Operator chooses Summary / Report
2. System calculates:
   - Total assets
   - Overdue count
   - Due-soon count
   - OK count
   - Breakdown by environment
   - Breakdown by owner
3. Report is displayed in the console

### Demo Seed Flow

1. Operator chooses Load Demo Data
2. System inserts sample owners and assets with relative expiry dates
3. Operator can immediately demo due-soon, overdue, renew, and report flows

---

## MAIN FEATURES

### 1. Owner Registry

Operators can:

- Add owners (name + email)
- List owners
- Use owners when registering or reassigning assets

### 2. Asset Metadata Tracking

Operators can track:

- Certificates
- API tokens
- Client secrets

For each asset, the system stores only safe metadata:

- Name
- Type
- Environment
- Expiry date
- Owner
- Service name
- Notes
- Lifecycle status (`active` in MVP)

**Secret values are never accepted or stored.**

Expiry status (`OK` / `DUE_SOON` / `OVERDUE`) is **computed** from the expiry date — it is not stored as a separate editable field.

### 3. Due Soon & Overdue Visibility

The application highlights:

- Assets already past expiry (overdue)
- Assets approaching expiry within a configured threshold (due soon)
- Healthy assets that are still within safe window

### 4. Renewal History

When an asset is renewed, the system records:

- Old expiry date
- New expiry date
- Renewed-on date
- Optional note

This creates an auditable renewal trail without storing credentials.

### 5. Ownership Accountability

The system supports:

- Clear owner assignment at registration
- Later reassignment when responsibility changes
- Owner-based reporting

### 6. Environment-Aware Reporting

Operators can see:

- What is expiring in prod vs qa vs dev
- Which owner has the most overdue / due-soon assets
- A simple operational summary for standup or handover

### 7. Demo Data for Local Testing

The application can load fake-but-realistic metadata so the full flow can be demonstrated without company secrets.

---

## FUNCTIONAL REQUIREMENTS

### Module 1 — Owner Management

**Features**

- Add owner
- List owners
- Prevent duplicate email

**Fields**

- `id`
- `name`
- `email` (unique)

**Console Operations**

- Add Owner
- List Owners

---

### Module 2 — Asset Registry

**Features**

- Add asset metadata
- List assets
- Update asset details (safe fields only: name, type, environment, expiry date, owner, service name, notes)
- Store lifecycle status (`active` by default in MVP; deactivate/delete is future scope)

**Asset Types**

- `certificate`
- `api_token`
- `client_secret`

**Environments**

- `dev`
- `qa`
- `prod`

**Fields**

- `id`
- `name`
- `asset_type`
- `environment`
- `expiry_date` (`YYYY-MM-DD`)
- `owner_id`
- `service_name`
- `notes`
- `status` (lifecycle status; default `active`)

**Note on “status”**

- **Lifecycle status** (`status` column): whether the asset is still tracked — MVP value is always `active`
- **Expiry status** (computed): `OK` / `DUE_SOON` / `OVERDUE` from the expiry date via the classification engine

**Console Operations**

- Add Asset
- List Assets
- View Asset Detail
- Update Asset

**Validation Rules**

- Name must not be empty
- Service name must not be empty
- Asset type must be one of the allowed values
- Environment must be one of the allowed values
- Expiry date must be a valid `YYYY-MM-DD`
- Owner must exist
- Notes must not contain secret-like values if a basic guard is enabled (optional)
- Secret value fields are intentionally not part of the schema

---

### Module 3 — Expiry Classification Engine

**Features**

- Calculate days remaining / days overdue
- Classify each asset as `OK`, `DUE_SOON`, or `OVERDUE`
- List due-soon assets
- List overdue assets

**Default Threshold**

- Due soon = expiry within the next **14 days** (configurable constant)

**Classification (expiry status)**

| Condition | Expiry Status |
|---|---|
| `expiry_date < today` | `OVERDUE` |
| `today <= expiry_date <= today + threshold` | `DUE_SOON` |
| `expiry_date > today + threshold` | `OK` |

**Console Operations**

- View Due Soon
- View Overdue

---

### Module 4 — Renewal Management

**Features**

- Renew asset
- Store renewal history
- Update current expiry on the asset

**Fields (`renewals`)**

- `id`
- `asset_id`
- `old_expiry_date`
- `new_expiry_date`
- `renewed_on`
- `note`

**Console Operations**

- Renew Asset
- View Renewal History (optional in MVP)

**Validation Rules**

- Asset must exist
- New expiry date must be valid
- New expiry date must be later than the old expiry date

---

### Module 5 — Ownership Reassignment

**Features**

- Change the current owner of an existing asset
- Leave existing renewal history unchanged
- Ownership-change audit trail is future scope (not part of MVP)

**Console Operations**

- Reassign Owner

---

### Module 6 — Reporting & Summary

**Features**

- Total assets
- Overdue count
- Due-soon count
- OK count
- Count by environment
- Count / list by owner

**Console Operations**

- Summary Report
- Report by Owner
- Report by Environment

**Example Summary Output**

```text
Total assets: 4
Overdue: 1
Due soon: 2
OK: 1

By environment:
  prod: 3
  qa: 1

By owner:
  Alice Platform: 2
  Bob Security: 1
  Cara Payments: 1
```

---

### Module 7 — Demo Seed

**Features**

- Insert sample owners
- Insert sample assets with relative dates
- Support local demos without real credentials

**Sample Owners**

| Name | Email |
|---|---|
| Alice Platform | alice@example.com |
| Bob Security | bob@example.com |
| Cara Payments | cara@example.com |

**Sample Assets**

| Name | Type | Env | Expiry | Owner | Service |
|---|---|---|---|---|---|
| api.company.com TLS | certificate | prod | today + 12 days | Alice | edge-gateway |
| GitHub Actions deploy token | api_token | prod | today - 3 days | Bob | ci-cd |
| Payment gateway client secret | client_secret | prod | today + 40 days | Cara | payments-api |
| staging.internal TLS | certificate | qa | today + 5 days | Alice | staging-portal |

---

## DATA MODEL (PostgreSQL)

### Table: `owners`

| Column | Type | Meaning |
|---|---|---|
| `id` | INTEGER PK | Auto id |
| `name` | TEXT | Person / team name |
| `email` | TEXT UNIQUE | Contact email |

### Table: `assets`

| Column | Type | Meaning |
|---|---|---|
| `id` | INTEGER PK | Auto id |
| `name` | TEXT | Asset display name |
| `asset_type` | TEXT | `certificate` / `api_token` / `client_secret` |
| `environment` | TEXT | `dev` / `qa` / `prod` |
| `expiry_date` | TEXT | `YYYY-MM-DD` |
| `owner_id` | INTEGER FK | Responsible owner |
| `service_name` | TEXT | Related service |
| `notes` | TEXT | Optional note (no secrets) |
| `status` | TEXT | Lifecycle status; default `active` (deactivate is future scope) |

### Table: `renewals`

| Column | Type | Meaning |
|---|---|---|
| `id` | INTEGER PK | Auto id |
| `asset_id` | INTEGER FK | Renewed asset |
| `old_expiry_date` | TEXT | Previous expiry |
| `new_expiry_date` | TEXT | Updated expiry |
| `renewed_on` | TEXT | Renewal date |
| `note` | TEXT | Optional note |

---

## COMPLEXITY LEVEL 1

### Smart Rules & Expiry Engine

**Objective**

Enhance the system with:

- Rule-based validations
- Due / overdue classification
- Renewal and ownership workflows
- Clear operational reporting

### RULES

#### 1. Expiry Threshold Rules

- Mark asset `DUE_SOON` when expiry is within N days (default 14)
- Mark asset `OVERDUE` when expiry date is before today
- Keep threshold as a named constant (no magic numbers)

#### 2. Asset Validation Rules

- Owner must exist before asset creation / reassignment
- Asset type and environment must be from allowed enums
- Expiry date format must be `YYYY-MM-DD`
- Asset name and service name must not be empty

#### 3. Renewal Rules

- New expiry must be after old expiry
- Every renewal must write a `renewals` history row
- Current asset expiry must update only after a successful renewal write

#### 4. Safety Rules

- No column or input field for secret / token / password values
- Notes are for operational comments only (example: “rotate before Friday release”)
- Demo seed must use fake metadata only

### Expected Design

```text
ExpiryPolicy
├── DefaultExpiryPolicy
└── StrictExpiryPolicy

AssetRepository (PostgreSQL)
OwnerRepository (PostgreSQL)
RenewalRepository (PostgreSQL)
```

- `DefaultExpiryPolicy` / `StrictExpiryPolicy`: different due-soon thresholds for classification
- Repositories talk to PostgreSQL for owners, assets, and renewals
- MVP runtime uses PostgreSQL + default expiry policy

Example service flow:

```text
AssetService -> AssetRepository, OwnerRepository, ExpiryPolicy
RenewalService -> AssetRepository, RenewalRepository
ReportService -> AssetRepository, ExpiryPolicy
```

---

## COMPLEXITY LEVEL 2

### Cloud Metadata Sync (Optional / Future Enhancement)

**Objective**

Enhance the system by syncing **expiry metadata** from a cloud secret store (for example Azure Key Vault), without storing secret values and without live token validation.

### SYNC FEATURES

1. **Import certificate / secret metadata**
   - Name
   - Enabled / disabled status
   - Expiry date
   - Last synced timestamp

2. **Verify status (metadata only)**
   - `ok`
   - `missing`
   - `disabled`
   - `expired`

3. **Sync error handling**
   - Record sync failures clearly
   - Keep local manual assets intact

### Important Scope Boundary

| In scope | Out of scope |
|---|---|
| Read expiry / enabled metadata | Store secret values |
| Map cloud items to local assets | Decrypt or print secrets |
| Show sync status | Live API call using the real token to “validate” it |

### Expected Design

```text
SecretStoreClient
├── AzureKeyVaultClient
└── MockSecretStoreClient
```

Provider selected by configuration / environment variables.

### Azure Prerequisites (if enabled later)

- Azure tenant + App Registration
- Key Vault access
- Permissions to list certificates / secrets metadata
- Local config via environment variables (never hard-coded secrets)

---

## COMPLEXITY LEVEL 3

### Multi-User Access, Excel Import & Notifications

**Objective**

Increase real-world usefulness by supporting project-based access, bulk data import, and expiry reminders — without storing secret values.

### 1. Multi-User Roles & Project Visibility

Introduce login-based access with clear role separation:

| Role | Access |
|---|---|
| Owner | Manage projects, add/edit assets, renew, reassign, import Excel, view all project data |
| User (project member) | View-only access to their assigned project(s); cannot add, edit, renew, or import |

Expected behavior:

- Owner can manage all projects and project membership
- Users belong to specific project(s) and can see only that project’s assets, due-soon/overdue lists, and reports
- Users cannot modify or add anything

### 2. Excel / CSV Upload (Owner only)

Provide an Owner option to upload asset metadata directly from Excel/CSV.

Expected columns (metadata only):

- name, asset_type, environment, expiry_date, owner/email, service_name, project, notes

Rules:

- Validate required fields, enums, and date format before insert
- Reject files that contain secret/token/password-like columns
- Show import summary (success count / failed rows with reason)

### 3. Notification / Reminder Feature

Send reminders for assets that are due soon or already overdue.

Notification triggers:

- Asset enters due-soon window
- Asset becomes overdue
- Optional digest (daily/weekly summary for Owner)

Channels (as available):

- Email
- Microsoft Teams / similar workplace notification (optional)

### 4. Simple Web UI (Optional Enhancement)

Add a basic web UI on top of the same backend services for easier day-to-day use.

Expected scope:

- Login screen
- Owner dashboard: projects, assets, due-soon/overdue, renew, Excel import
- User (viewer) dashboard: read-only project asset list and expiry status
- No secret values shown or accepted in the UI

---

## DESIGN EXPECTATION

### Layered Architecture

```text
Console UI (menu)
    -> Services (OwnerService, AssetService, RenewalService, ReportService)
        -> Repositories / Policies
            -> PostgreSQL
```

---

## SOLUTION REQUIREMENTS

The solution must include:

1. Console-based application with a clear menu-driven flow
2. Relational SQL database (PostgreSQL)
3. Layered architecture (UI → Service → Repository)
4. Clean code practices (clear naming, small functions, constants instead of magic numbers)
5. Rule-based due / overdue classification
6. Renewal history tracking
7. Demo seed data for local testing
8. Git-based development workflow
9. No storage of secret values at any point

---

## FUTURE SCOPE

### Optional (if time permits before the demo)

- Configurable due-soon threshold from config file
- Export summary report to CSV
- Search / filter assets by type, environment, or owner

### Later Versions

- Deactivate / archive assets (lifecycle status beyond `active`)
- Azure Key Vault metadata sync
- Web dashboard on top of the same service layer
- Audit log of all create / renew / reassign actions

---

## NON-GOALS (EXPLICIT)

To keep the project focused and safe, CertWatch will **not**:

- Store raw certificate private keys, API tokens, or client secret values
- Perform live authentication against Azure / GitHub / third-party APIs using those secrets
- Replace enterprise secret managers (Vault, Azure Key Vault, etc.)
- Act as a full certificate lifecycle / PKI platform

CertWatch is an **expiry visibility and ownership tracker**, not a secret vault or token verifier.
