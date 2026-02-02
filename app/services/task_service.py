from typing import List, Optional
from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.task import Task, TaskStatus, TaskPriority
from app.models.user import User, UserRole
from app.schemas.task import TaskCreate, TaskUpdate
from app.repositories.task_repo import TaskRepository
from app.repositories.project_repo import ProjectRepository

class TaskService:
    def __init__(self, session: AsyncSession):
        self.repo = TaskRepository(session)
        self.project_repo = ProjectRepository(session)
        self.session = session

    async def _check_project_access(self, user: User, project_id: int) -> None:
        project = await self.project_repo.get_by_id(project_id)
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")
        if project.owner_id != user.id and user.role != UserRole.ADMIN:
             raise HTTPException(status_code=403, detail="Not enough permissions")

    async def get_tasks(
        self,
        user: User,
        project_id: int,
        skip: int = 0,
        limit: int = 100,
        status: Optional[TaskStatus] = None,
        priority: Optional[TaskPriority] = None
    ) -> List[Task]:
        await self._check_project_access(user, project_id)
        return await self.repo.get_multi_by_project(project_id, skip, limit, status, priority)

    async def create_task(self, user: User, project_id: int, task_in: TaskCreate) -> Task:
        await self._check_project_access(user, project_id)
        
        task = Task(
            title=task_in.title,
            description=task_in.description,
            status=task_in.status,
            priority=task_in.priority,
            due_date=task_in.due_date,
            project_id=project_id
        )
        await self.repo.create(task)
        await self.session.commit()
        await self.session.refresh(task)
        return task

    async def update_task(self, user: User, task_id: int, task_in: TaskUpdate) -> Task:
        task = await self.repo.get_by_id(task_id)
        if not task:
            raise HTTPException(status_code=404, detail="Task not found")
        
        # Check project access via task's project
        await self._check_project_access(user, task.project_id)

        update_data = task_in.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(task, field, value)

        await self.session.commit()
        await self.session.refresh(task)
        return task

    async def delete_task(self, user: User, task_id: int) -> None:
        task = await self.repo.get_by_id(task_id)
        if not task:
            raise HTTPException(status_code=404, detail="Task not found")
            
        await self._check_project_access(user, task.project_id)
        
        await self.repo.delete(task)
        await self.session.commit()
