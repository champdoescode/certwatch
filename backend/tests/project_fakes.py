"""In-memory fakes for project storage."""

from certwatch.domain.project import Project
from certwatch.domain.project_errors import DuplicateProjectNameError, ProjectNotFoundError

DEFAULT_PROJECT_ID = 1
DEFAULT_PROJECT_NAME = "Edge Gateway"
DEFAULT_PROJECT_OWNER_ID = 1


class InMemoryProjectRepository:
    def __init__(self) -> None:
        self._projects: list[Project] = []
        self._next_id = 1

    def add(self, name: str, owner_id: int) -> Project:
        if self.name_exists_for_owner(owner_id, name):
            raise DuplicateProjectNameError(name)
        project = Project(id=self._next_id, name=name, owner_id=owner_id)
        self._projects.append(project)
        self._next_id += 1
        return project

    def list_all(self) -> list[Project]:
        return sorted(self._projects, key=_project_list_order)

    def list_for_owner(self, owner_id: int) -> list[Project]:
        return [
            project
            for project in self.list_all()
            if project.owner_id == owner_id
        ]

    def get_by_id(self, project_id: int) -> Project:
        for project in self._projects:
            if project.id == project_id:
                return project
        raise ProjectNotFoundError(project_id)

    def name_exists_for_owner(self, owner_id: int, name: str) -> bool:
        return any(
            project.owner_id == owner_id and project.name == name
            for project in self._projects
        )


def projects_with_default() -> InMemoryProjectRepository:
    projects = InMemoryProjectRepository()
    projects.add(DEFAULT_PROJECT_NAME, DEFAULT_PROJECT_OWNER_ID)
    return projects


def _project_list_order(project: Project) -> tuple[str, int]:
    return (project.name, project.id)
