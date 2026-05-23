from typing import List, Optional, Dict
from dataclasses import dataclass
import time


@dataclass
class TeamMember:
    user_id: int
    username: str
    email: str
    role: str
    joined_at: float
    is_active: bool = True


@dataclass
class TeamProject:
    id: int
    name: str
    description: str
    created_by: int
    created_at: float
    updated_at: float
    member_count: int


class TeamCollaboration:
    def __init__(self):
        self.projects: Dict[int, TeamProject] = {}
        self._project_counter = 0

    def create_project(self, name: str, description: str, created_by: int) -> TeamProject:
        self._project_counter += 1
        now = time.time()
        project = TeamProject(
            id=self._project_counter,
            name=name,
            description=description,
            created_by=created_by,
            created_at=now,
            updated_at=now,
            member_count=1,
        )
        self.projects[project.id] = project
        return project

    def get_project(self, project_id: int) -> Optional[TeamProject]:
        return self.projects.get(project_id)

    def get_user_projects(self, user_id: int, team_member_ids: List[int]) -> List[TeamProject]:
        return [
            p for p in self.projects.values()
            if p.created_by == user_id or p.created_by in team_member_ids
        ]

    def update_project(self, project_id: int, name: Optional[str] = None,
                       description: Optional[str] = None) -> bool:
        project = self.projects.get(project_id)
        if not project:
            return False
        if name:
            project.name = name
        if description:
            project.description = description
        project.updated_at = time.time()
        return True

    def delete_project(self, project_id: int) -> bool:
        return self.projects.pop(project_id, None) is not None


team_collab = TeamCollaboration()
