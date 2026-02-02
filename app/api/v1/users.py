from typing import Any, List
from fastapi import APIRouter, HTTPException, Depends
from app.api.deps import SessionDep, CurrentUser
from app.schemas.user import UserResponse, UserUpdate
from app.models.user import UserRole
from app.services.user_service import UserService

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
    service = UserService(session)
    return await service.update_user(current_user, user_update)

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
    
    service = UserService(session)
    return await service.get_multi(skip=skip, limit=limit)
