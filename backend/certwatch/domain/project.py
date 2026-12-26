"""Project domain models."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Project:
    id: int
    name: str
    owner_id: int


@dataclass(frozen=True)
class ProjectView:
    id: int
    name: str
    owner_id: int
    owner_name: str
    asset_count: int
    overdue_count: int
    due_soon_count: int
    ok_count: int
    action_status: str


@dataclass(frozen=True)
class ProjectSummary:
    total_projects: int
    projects_needing_action: int
    overdue_project_count: int
    due_soon_project_count: int
    ok_project_count: int
    projects: tuple[ProjectView, ...]
