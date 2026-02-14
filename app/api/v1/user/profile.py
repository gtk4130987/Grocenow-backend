from typing import Any, Optional
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import Optional
from app.core.database import get_db
from app.api.deps import get_current_active_user
from app.models.user import User
from app.schemas.user import UserResponse, UserUpdate
from app.crud import profile_address as crud

router = APIRouter()

@router.get("/me", response_model=UserResponse)
def get_my_profile(
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Get current user profile."""
    return current_user


@router.put("/me", response_model=UserResponse)
async def update_my_profile(
    first_name: Optional[str] = Form(None),
    last_name: Optional[str] = Form(None),
    phone_number: Optional[str] = Form(None),
    profile_image: Optional[str] = Form(None),
    profile_photo: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Update current user profile - Form input with optional file upload."""
    
    # ✅ Add logging to debug
    import logging
    logger = logging.getLogger(__name__)
    
    if profile_photo:
        logger.info(f"File received: filename={profile_photo.filename}, content_type={profile_photo.content_type}")
    else:
        logger.info("No file received")
    
    user = await crud.update_profile(
        db=db,
        user_id=current_user.user_id,
        first_name=first_name,
        last_name=last_name,
        phone_number=phone_number,
        profile_image=profile_image,
        profile_photo=profile_photo
    )
    
    return user







