from typing import List, Optional
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.project import Project
from app.models.user import User, UserRole
from app.schemas.project import ProjectCreate, ProjectUpdate
from app.repositories.project_repo import ProjectRepository

class ProjectService:
    def __init__(self, session: AsyncSession):
        self.repo = ProjectRepository(session)
        self.session = session

    async def get_user_projects(self, user: User, skip: int = 0, limit: int = 100) -> List[Project]:
        # For simplicity, admins also see only their projects here OR we could let admins see all.
        # Requirement says "Owner is project creator". 
        return await self.repo.get_multi_by_owner(user.id, skip, limit)

    async def create_project(self, user: User, project_in: ProjectCreate) -> Project:
        project = Project(
            title=project_in.title,
            description=project_in.description,
            owner_id=user.id
        )
        await self.repo.create(project)
        await self.session.commit()
        await self.session.refresh(project)
        return project

    async def get_project(self, user: User, project_id: int) -> Project:
        project = await self.repo.get_by_id(project_id)
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")
        if project.owner_id != user.id and user.role != UserRole.ADMIN:
             raise HTTPException(status_code=403, detail="Not enough permissions")
        return project

    async def update_project(self, user: User, project_id: int, project_in: ProjectUpdate) -> Project:
        project = await self.get_project(user, project_id)
        # Check permissions specifically for modification
        if project.owner_id != user.id and user.role != UserRole.ADMIN:
             raise HTTPException(status_code=403, detail="Not enough permissions")

        if project_in.title is not None:
            project.title = project_in.title
        if project_in.description is not None:
            project.description = project_in.description
        
        await self.session.commit()
        await self.session.refresh(project)
        return project

    async def delete_project(self, user: User, project_id: int) -> None:
        project = await self.get_project(user, project_id)
        if project.owner_id != user.id and user.role != UserRole.ADMIN:
             raise HTTPException(status_code=403, detail="Not enough permissions")
        
        await self.repo.delete(project)
        await self.session.commit()
