from typing import Any, List
from fastapi import APIRouter, Depends, Query, status
from app.api.deps import SessionDep, CurrentUser
from app.schemas.project import ProjectCreate, ProjectUpdate, ProjectResponse
from app.services.project_service import ProjectService

router = APIRouter()

@router.get("/", response_model=List[ProjectResponse])
async def read_projects(
    session: SessionDep,
    current_user: CurrentUser,
    skip: int = 0,
    limit: int = 100,
) -> Any:
    """
    Retrieve projects owned by current user (or all if admin - logic in service).
    """
    service = ProjectService(session)
    return await service.get_user_projects(current_user, skip, limit)

@router.post("/", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
async def create_project(
    session: SessionDep,
    current_user: CurrentUser,
    project_in: ProjectCreate,
) -> Any:
    """
    Create new project.
    """
    service = ProjectService(session)
    return await service.create_project(current_user, project_in)

@router.get("/{project_id}", response_model=ProjectResponse)
async def read_project(
    project_id: int,
    session: SessionDep,
    current_user: CurrentUser,
) -> Any:
    """
    Get specific project by ID.
    """
    service = ProjectService(session)
    return await service.get_project(current_user, project_id)

@router.patch("/{project_id}", response_model=ProjectResponse)
async def update_project(
    project_id: int,
    session: SessionDep,
    current_user: CurrentUser,
    project_in: ProjectUpdate,
) -> Any:
    """
    Update project.
    """
    service = ProjectService(session)
    return await service.update_project(current_user, project_id, project_in)

@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_project(
    project_id: int,
    session: SessionDep,
    current_user: CurrentUser,
) -> Any:
    """
    Delete project.
    """
    service = ProjectService(session)
    await service.delete_project(current_user, project_id)
