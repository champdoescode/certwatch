"""Domain errors for project management."""

from certwatch.errors import CertWatchError


class ProjectValidationError(CertWatchError):
    """Raised when project input fails validation."""


class ProjectNotFoundError(CertWatchError):
    """Raised when a project id is not registered."""

    def __init__(self, project_id: int) -> None:
        super().__init__(f"Project not found: {project_id}")
        self.project_id = project_id


class DuplicateProjectNameError(CertWatchError):
    """Raised when an owner already has a project with that name."""

    def __init__(self, name: str) -> None:
        super().__init__(f"Project name already exists for this owner: {name}")
        self.name = name
