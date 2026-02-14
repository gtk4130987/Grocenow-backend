from datetime import datetime, timedelta
from typing import Any, Optional

from fastapi import APIRouter, Depends, HTTPException, status, Response, Request, Cookie, Form, UploadFile, File
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr

from app.core.database import get_db
from app.core.security import create_access_token, create_refresh_token, decode_token
from app.core.config import settings
from app.schemas.auth import Token, LoginRequest
from app.schemas.user import UserResponse
from app.crud import auth as auth_crud
from app.api.deps import get_current_user, http_bearer
from app.models.user import User
from app.models.auth import RefreshTokenFamily
from app.utils.github_storage import github_storage, generate_unique_filename
from app.utils.email import send_otp_email
import secrets
import string


import logging

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/signup", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def signup(
    db: Session = Depends(get_db),
    email: str = Form(..., description="User email address"),
    password: str = Form(..., min_length=8, max_length=100, description="User password"),
    first_name: str = Form(..., min_length=1, max_length=100, description="First name"),
    last_name: str = Form(..., min_length=1, max_length=100, description="Last name"),
    phone_number: Optional[str] = Form(None, min_length=10, max_length=20, description="Phone number"),
    profile_image: Optional[UploadFile] = File(None, description="Profile picture")
) -> Any:
    # Delegate actual signup logic to business layer function
    user = await auth_crud.signup_user(
        db=db,
        email=email,
        password=password,
        first_name=first_name,
        last_name=last_name,
        phone_number=phone_number,
        profile_image=profile_image,
        logger=logger
    )
    return user

@router.post("/forget-password", status_code=status.HTTP_200_OK)
async def forget_password(
    email: str = Form(..., description="Registered email address"),
    db: Session = Depends(get_db)
) -> Any:
    """Send OTP to registered email for password reset."""
    result = await auth_crud.generate_password_reset_otp(db, email, logger)
    return result


@router.post("/reset-password", status_code=status.HTTP_200_OK)
def reset_password(
    email: str = Form(..., description="Registered email address"),
    otp: str = Form(..., min_length=6, max_length=6, description="6-digit OTP"),
    new_password: str = Form(..., min_length=8, description="New password"),
    confirm_password: str = Form(..., min_length=8, description="Confirm new password"),
    db: Session = Depends(get_db)
) -> Any:
    """Reset password using OTP."""
    result = auth_crud.reset_password_with_otp(
        db, email, otp, new_password, confirm_password
    )
    return result


@router.post("/login", response_model=Token)
def login(
    response: Response,
    request: Request,
    email: str = Form(..., description="User email address"),
    password: str = Form(..., description="User password"),
    db: Session = Depends(get_db)
) -> Any:
    """Form-based login endpoint."""
    user = auth_crud.authenticate_user(
        db=db,
        email=email,
        password=password
    )
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return auth_crud.create_login_response(user, db, response, request)


@router.post("/refresh", response_model=Token)
def refresh_token_route(
    response: Response,
    db: Session = Depends(get_db),
    refresh_token: Optional[str] = Cookie(None)
) -> Any:
    return auth_crud.refresh_token(db, response, refresh_token)


@router.post("/logout", status_code=status.HTTP_200_OK)
def logout(
    response: Response,
    current_user: User = Depends(get_current_user),
    token: str = Depends(http_bearer),
    refresh_token: Optional[str] = Cookie(None),
    db: Session = Depends(get_db)
) -> Any:
    """Logout endpoint (single device)."""
    return auth_crud.logout_user(
        db=db,
        response=response,
        current_user=current_user,
        access_token=token.credentials,
        refresh_token=refresh_token
    )


@router.post("/logout-all", status_code=status.HTTP_200_OK)
def logout_all_devices(
    response: Response,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> Any:
    """Logout from all devices."""
    count = auth_crud.revoke_all_user_tokens(db, current_user.user_id)
    auth_crud.delete_refresh_token_cookie(response)
    
    return {
        "message": "Successfully logged out from all devices",
        "sessions_revoked": count,
        "detail": "You need to login again on all devices"
    }



@router.get("/me", response_model=UserResponse)
def read_users_me(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> Any:
    """Get current user profile."""
    return current_user


@router.get("/sessions")
def get_active_sessions(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> Any:
    """Get all active sessions/devices for current user."""
    sessions = auth_crud.get_user_active_sessions(db, current_user.user_id)
    
    return {
        "active_sessions": [
            {
                "family_id": s.family_id,
                "browser_info": s.browser_info,
                "created_at": s.created_at,
                "last_rotated_at": s.last_rotated_at
            }
            for s in sessions
        ]
    }


@router.post("/verify-token", status_code=status.HTTP_200_OK)
def verify_token(
    current_user: User = Depends(get_current_user)
) -> Any:
    """Verify if access token is valid and not revoked."""
    return {
        "valid": True,
        "user_id": current_user.user_id,
        "email": current_user.email
    }
