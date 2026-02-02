from typing import Any, Annotated
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import SessionDep, CurrentUser
from app.schemas.user import Token, UserResponse, UserCreate
from app.services.auth_service import AuthService

router = APIRouter()

@router.post("/login", response_model=Token)
async def login_access_token(
    session: SessionDep,
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()]
) -> Any:
    """
    OAuth2 compatible token login, get an access token for future requests.
    """
    auth_service = AuthService(session)
    user = await auth_service.authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Incorrect email or password"
        )
    return auth_service.create_tokens(user.id)

@router.post("/register", response_model=UserResponse)
async def register_user(
    session: SessionDep,
    user_in: UserCreate,
) -> Any:
    """
    Create new user without the need to be logged in.
    """
    auth_service = AuthService(session)
    user = await auth_service.create_user(user_in)
    return user

@router.post("/refresh-token", response_model=Token)
async def refresh_token(
    current_user: CurrentUser,
    session: SessionDep,
) -> Any:
    """
    Refresh access token (simple implementation, real world might decode refresh token).
    """
    # In a full impl, we should validate the refresh token specifically.
    # Here we just reissue if the user is authenticated (via existing token).
    auth_service = AuthService(session)
    return auth_service.create_tokens(current_user.id)
