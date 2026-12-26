"""PostgreSQL persistence for projects."""

from certwatch.config.settings import Settings
from certwatch.db.connection import open_connection
from certwatch.db.session import (
    DatabaseQueryError,
    DatabaseRow,
    MissingDatabaseRowError,
    UniqueConstraintError,
)
from certwatch.domain.project import Project
from certwatch.domain.project_errors import (
    DuplicateProjectNameError,
    ProjectNotFoundError,
)
from certwatch.errors import CertWatchError
from certwatch.repositories.project_sql import (
    COLUMN_ID,
    COLUMN_NAME,
    COLUMN_OWNER_ID,
    INSERT_PROJECT,
    SELECT_PROJECT_BY_ID,
    SELECT_PROJECT_NAME_FOR_OWNER,
    SELECT_PROJECTS,
    SELECT_PROJECTS_FOR_OWNER,
)


class ProjectRepositoryError(CertWatchError):
    """Raised when a project database operation fails."""


class PostgresProjectRepository:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    def add(self, name: str, owner_id: int) -> Project:
        try:
            return self._insert_project(name, owner_id)
        except UniqueConstraintError as error:
            raise DuplicateProjectNameError(name) from error
        except DatabaseQueryError as error:
            raise ProjectRepositoryError(
                f"Could not add project '{name}'."
            ) from error

    def list_all(self) -> list[Project]:
        try:
            return self._fetch_projects(SELECT_PROJECTS, ())
        except DatabaseQueryError as error:
            raise ProjectRepositoryError("Could not list projects.") from error

    def list_for_owner(self, owner_id: int) -> list[Project]:
        try:
            return self._fetch_projects(SELECT_PROJECTS_FOR_OWNER, (owner_id,))
        except DatabaseQueryError as error:
            raise ProjectRepositoryError(
                f"Could not list projects for owner #{owner_id}."
            ) from error

    def get_by_id(self, project_id: int) -> Project:
        try:
            return self._fetch_project(project_id)
        except DatabaseQueryError as error:
            raise ProjectRepositoryError(
                f"Could not load project #{project_id}."
            ) from error

    def name_exists_for_owner(self, owner_id: int, name: str) -> bool:
        try:
            return self._name_is_registered(owner_id, name)
        except DatabaseQueryError as error:
            raise ProjectRepositoryError(
                f"Could not check project name '{name}'."
            ) from error

    def _insert_project(self, name: str, owner_id: int) -> Project:
        try:
            return self._insert_project_row(name, owner_id)
        except MissingDatabaseRowError as error:
            raise ProjectRepositoryError(
                f"Project write for '{name}' returned no row."
            ) from error

    def _insert_project_row(self, name: str, owner_id: int) -> Project:
        with open_connection(self._settings) as session:
            row = session.require_one(INSERT_PROJECT, (name, owner_id))
            session.commit()
        return _project_from_row(row)

    def _fetch_projects(
        self, statement: str, parameters: tuple[object, ...]
    ) -> list[Project]:
        with open_connection(self._settings) as session:
            rows = session.fetch_all(statement, parameters)
        return [_project_from_row(row) for row in rows]

    def _name_is_registered(self, owner_id: int, name: str) -> bool:
        with open_connection(self._settings) as session:
            return session.has_matching_row(
                SELECT_PROJECT_NAME_FOR_OWNER, (owner_id, name)
            )

    def _fetch_project(self, project_id: int) -> Project:
        try:
            return self._fetch_project_row(project_id)
        except MissingDatabaseRowError as error:
            raise ProjectNotFoundError(project_id) from error

    def _fetch_project_row(self, project_id: int) -> Project:
        with open_connection(self._settings) as session:
            return _project_from_row(
                session.require_one(SELECT_PROJECT_BY_ID, (project_id,))
            )


def _project_from_row(row: DatabaseRow) -> Project:
    return Project(
        id=row.integer(COLUMN_ID),
        name=row.text(COLUMN_NAME),
        owner_id=row.integer(COLUMN_OWNER_ID),
    )
