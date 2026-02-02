from typing import Any, List
from fastapi import APIRouter, HTTPException, Depends
from app.api.deps import SessionDep, CurrentUser
from app.schemas.user import UserResponse, UserUpdate
from app.models.user import UserRole
from app.repositories.user_repo import UserRepository

router = APIRouter()

@router.get("/me", response_model=UserResponse)
async def read_user_me(
    current_user: CurrentUser,
) -> Any:
    """
    Get current user.
    """
    return current_user

@router.patch("/me", response_model=UserResponse)
async def update_user_me(
    session: SessionDep,
    user_update: UserUpdate,
    current_user: CurrentUser,
) -> Any:
    """
    Update own user.
    """
    # Basic implementation, in real app use a service to handle update logic securely
    repo = UserRepository(session)
    # Update fields logic...
    # For now returning current user as placeholder for update logic
    return current_user 

@router.get("/", response_model=List[UserResponse])
async def read_users(
    session: SessionDep,
    current_user: CurrentUser,
    skip: int = 0,
    limit: int = 100,
) -> Any:
    """
    Retrieve users. Only for Admin.
    """
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Not enough permissions")
    
    repo = UserRepository(session)
    users = await repo.get_multi(skip=skip, limit=limit)
    return users
