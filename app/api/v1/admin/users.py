from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException, status, Query, Form,File,UploadFile
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.api.deps import require_role
from app.models.user import User
from app.schemas.user import UserResponse, UserUpdate
from app.crud import user as user_crud
from typing import Optional


router = APIRouter()


@router.get("/users", response_model=List[UserResponse])
async def list_all_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin"))
) -> Any:
    """List all users (Admin only)."""
    return user_crud.get_users(db, skip=skip, limit=limit)


@router.get("/users/{user_id}", response_model=UserResponse)
async def get_user_details(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin"))
) -> Any:
    """Get user details by ID (Admin only)."""
    user = user_crud.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user



@router.put("/users/{user_id}", response_model=UserResponse)
async def admin_update_user(
    user_id: int,
    email: Optional[str] = Form(None, description="User email"),
    first_name: Optional[str] = Form(None, description="First name"),
    last_name: Optional[str] = Form(None, description="Last name"),
    phone_number: Optional[str] = Form(None, description="Phone number"),
    profile_image: Optional[str] = Form(None, description="Profile image URL"),
    profile_photo: Optional[UploadFile] = File(None, description="Profile photo file"),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin"))
) -> Any:
    """Update any user's profile (Admin only) - Form fields with optional file upload. Only provided fields will be updated."""
    
    # Helper function to check if value is valid (not empty, not placeholder)
    def is_valid_value(value: Optional[str]) -> bool:
        if value is None:
            return False
        value = value.strip()
        if not value or value.lower() in ["string", "none", ""]:
            return False
        return True
    
    # Build update dict from form fields (only include valid non-None values)
    update_data = {}
    
    if is_valid_value(email):
        update_data["email"] = email.strip()
    
    if is_valid_value(first_name):
        update_data["first_name"] = first_name.strip()
    
    if is_valid_value(last_name):
        update_data["last_name"] = last_name.strip()
    
    if is_valid_value(phone_number):
        update_data["phone_number"] = phone_number.strip()
    
    if is_valid_value(profile_image):
        update_data["profile_image"] = profile_image.strip()
    
    # Check if we have either form data or file upload
    if not update_data and not (profile_photo and profile_photo.filename):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No valid fields provided for update. Please provide at least one field to update."
        )
    
    # Create UserUpdate from form data
    try:
        user_update = UserUpdate(**update_data) if update_data else UserUpdate()
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Invalid data provided: {str(e)}"
        )
    
    return await user_crud.update_user_admin(
        db=db,
        user_id=user_id,
        user_update=user_update,
        current_admin_id=current_user.user_id,
        profile_photo=profile_photo
    )




@router.post("/users/{user_id}/deactivate", response_model=UserResponse)
async def admin_deactivate_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin"))
) -> Any:
    """Deactivate user account (Admin only)."""
    return user_crud.deactivate_user_admin(db, user_id, current_user.user_id)


@router.post("/users/{user_id}/activate", response_model=UserResponse)
async def admin_activate_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin"))
) -> Any:
    """Activate user account (Admin only)."""
    return user_crud.activate_user_admin(db, user_id)


@router.delete("/users/{user_id}", status_code=status.HTTP_200_OK)
async def admin_delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin"))
) -> Any:
    """Permanently delete user (Admin only)."""
    return user_crud.delete_user_admin(db, user_id, current_user.user_id)


@router.get("/roles")
async def list_all_roles(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin"))
) -> Any:
    """Get all roles (Admin only)."""
    return user_crud.get_all_roles(db)


@router.post("/roles")
async def create_new_role(
    role_name: str = Form(..., description="Name of the role"),
    description: str = Form("", description="Role description"),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin"))
) -> Any:
    """Create new role (Admin only) - Form fields."""
    return user_crud.create_role_admin(db, role_name, description)


@router.get("/users/{user_id}/roles")
async def get_user_roles(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin"))
) -> Any:
    """Get all roles assigned to user (Admin only)."""
    return user_crud.get_user_roles(db, user_id)


@router.post("/users/{user_id}/roles/{role_id}")
async def assign_role_to_user(
    user_id: int,
    role_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin"))
) -> Any:
    """Assign role to user (Admin only)."""
    return user_crud.assign_role_to_user_admin(db, user_id, role_id, current_user.user_id)


@router.delete("/users/{user_id}/roles/{role_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_role_from_user(
    user_id: int,
    role_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin"))
) -> None:
    """Remove role from user (Admin only)."""
    user_crud.remove_role_from_user_admin(db, user_id, role_id)


@router.delete("/roles/{role_id}", status_code=status.HTTP_200_OK)
async def delete_role(
    role_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin"))
) -> Any:
    """Delete role permanently (Admin only). Warning: This will remove all role assignments."""
    return user_crud.delete_role_admin(db, role_id)


@router.get("/scopes")
async def list_all_scopes(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin"))
) -> Any:
    """Get all scopes/permissions (Admin only)."""
    return user_crud.get_all_scopes(db)


@router.post("/scopes")
async def create_new_scope(
    scope_name: str = Form(..., description="Name of the scope/permission"),
    description: str = Form("", description="Scope description"),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin"))
) -> Any:
    """Create new scope/permission (Admin only) - Form fields."""
    return user_crud.create_scope_admin(db, scope_name, description)


@router.get("/roles/{role_id}/scopes")
async def get_role_scopes(
    role_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin"))
) -> Any:
    """Get all scopes assigned to role (Admin only)."""
    return user_crud.get_role_scopes(db, role_id)


@router.post("/roles/{role_id}/scopes/{scope_id}")
async def assign_scope_to_role(
    role_id: int,
    scope_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin"))
) -> Any:
    """Assign scope to role (Admin only)."""
    return user_crud.assign_scope_to_role_admin(db, role_id, scope_id)


@router.delete("/roles/{role_id}/scopes/{scope_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_scope_from_role(
    role_id: int,
    scope_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin"))
) -> None:
    """Remove scope from role (Admin only)."""
    user_crud.remove_scope_from_role_admin(db, role_id, scope_id)


@router.delete("/scopes/{scope_id}", status_code=status.HTTP_200_OK)
async def delete_scope(
    scope_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin"))
) -> Any:
    """Delete scope permanently (Admin only). Warning: This will remove all scope assignments."""
    return user_crud.delete_scope_admin(db, scope_id)