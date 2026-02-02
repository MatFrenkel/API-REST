from typing import List, Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.project import Project

class ProjectRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, project_id: int) -> Optional[Project]:
        result = await self.session.execute(select(Project).where(Project.id == project_id))
        return result.scalars().first()

    async def get_multi_by_owner(self, owner_id: int, skip: int = 0, limit: int = 100) -> List[Project]:
        result = await self.session.execute(
            select(Project).where(Project.owner_id == owner_id).offset(skip).limit(limit)
        )
        return list(result.scalars().all())

    async def create(self, project: Project) -> Project:
        self.session.add(project)
        await self.session.flush()
        return project

    async def delete(self, project: Project) -> None:
        await self.session.delete(project)
        await self.session.flush()
