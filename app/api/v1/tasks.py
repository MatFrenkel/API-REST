from typing import Any, List, Optional
from fastapi import APIRouter, Depends, Query, status
from app.api.deps import SessionDep, CurrentUser
from app.schemas.task import TaskCreate, TaskUpdate, TaskResponse
from app.models.task import TaskStatus, TaskPriority
from app.services.task_service import TaskService

router = APIRouter()

@router.get("/", response_model=List[TaskResponse])
async def read_tasks(
    session: SessionDep,
    current_user: CurrentUser,
    project_id: int,
    skip: int = 0,
    limit: int = 100,
    status: Optional[TaskStatus] = Query(None),
    priority: Optional[TaskPriority] = Query(None),
) -> Any:
    """
    Retrieve tasks for a specific project.
    """
    service = TaskService(session)
    return await service.get_tasks(
        current_user, project_id, skip, limit, status, priority
    )

@router.post("/", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
async def create_task(
    project_id: int,
    session: SessionDep,
    current_user: CurrentUser,
    task_in: TaskCreate,
) -> Any:
    """
    Create new task in a project.
    """
    service = TaskService(session)
    return await service.create_task(current_user, project_id, task_in)

@router.patch("/{task_id}", response_model=TaskResponse)
async def update_task(
    task_id: int,
    session: SessionDep,
    current_user: CurrentUser,
    task_in: TaskUpdate,
) -> Any:
    """
    Update a task.
    """
    service = TaskService(session)
    return await service.update_task(current_user, task_id, task_in)

@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(
    task_id: int,
    session: SessionDep,
    current_user: CurrentUser,
) -> Any:
    """
    Delete a task.
    """
    service = TaskService(session)
    await service.delete_task(current_user, task_id)
