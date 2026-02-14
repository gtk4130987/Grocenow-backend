from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models.user import User, UserAddress
from app.models.auth import UserRole, Role, Scope, RoleScope
from app.core.security import get_password_hash
from app.schemas.user import UserUpdate
from app.utils.github_storage import github_storage, generate_unique_filename
from fastapi import HTTPException, status, UploadFile,File



def get_user_by_id(db: Session, user_id: int) -> Optional[User]:
    """Get user by ID."""
    return db.query(User).filter(User.user_id == user_id).first()


def get_user_by_email(db: Session, email: str) -> Optional[User]:
    """Get user by email."""
    return db.query(User).filter(User.email == email).first()


def get_users(db: Session, skip: int = 0, limit: int = 100) -> List[User]:
    """Get list of users with pagination."""
    return db.query(User).offset(skip).limit(limit).all()


def create_user(
    db: Session,
    email: str,
    password: str,
    first_name: str,
    last_name: str,
    phone_number: Optional[str] = None
) -> User:
    """Create new user."""
    hashed_password = get_password_hash(password)
    user = User(
        email=email,
        password_hash=hashed_password,
        first_name=first_name,
        last_name=last_name,
        phone_number=phone_number
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def update_user(
    db: Session,
    user_id: int,
    update_data: Dict[str, Any]
) -> Optional[User]:
    """Update user information."""
    user = get_user_by_id(db, user_id)
    if user:
        for field, value in update_data.items():
            if hasattr(user, field) and value is not None:
                setattr(user, field, value)
        db.commit()
        db.refresh(user)
    return user


def update_user_password(
    db: Session,
    user_id: int,
    new_password: str
) -> Optional[User]:
    """Update user password."""
    user = get_user_by_id(db, user_id)
    if user:
        user.password_hash = get_password_hash(new_password)
        db.commit()
        db.refresh(user)
    return user


def deactivate_user(db: Session, user_id: int) -> Optional[User]:
    """Deactivate user account."""
    user = get_user_by_id(db, user_id)
    if user:
        user.is_active = False
        db.commit()
        db.refresh(user)
    return user


def activate_user(db: Session, user_id: int) -> Optional[User]:
    """Activate user account."""
    user = get_user_by_id(db, user_id)
    if user:
        user.is_active = True
        db.commit()
        db.refresh(user)
    return user


def delete_user(db: Session, user_id: int) -> bool:
    """Permanently delete user (hard delete)."""
    user = get_user_by_id(db, user_id)
    if user:
        db.delete(user)
        db.commit()
        return True
    return False



async def update_user_admin(
    db: Session,
    user_id: int,
    user_update: UserUpdate,
    current_admin_id: int,
    profile_photo: Optional[UploadFile] = None
) -> User:
    """Update any user's profile (Admin only) - includes validation and optional file upload."""
    user = get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="User not found"
        )
    
    # If email is being updated, check if it's already taken by another user
    if user_update.email and user_update.email != user.email:
        existing_user = get_user_by_email(db, user_update.email)
        if existing_user and existing_user.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered by another user"
            )
    
    # Handle profile photo upload if provided
    if profile_photo and profile_photo.filename:
        try:
            # Read file content
            file_content = await profile_photo.read()
            
            # Generate unique filename and upload to GitHub
            unique_filename = generate_unique_filename(profile_photo.filename, "user", user_id)
            profile_image_url = github_storage.upload_image(
                file_content=file_content,
                file_name=unique_filename,
                folder="profiles"
            )
            
            if not profile_image_url:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Failed to upload image to GitHub storage"
                )
            
            # Delete old profile image if exists
            if user.profile_image and user.profile_image.startswith("http"):
                github_storage.delete_image(user.profile_image)
            
            # Add profile image URL to update data
            update_data = user_update.model_dump(exclude_unset=True)
            update_data["profile_image"] = profile_image_url
            
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error uploading profile photo: {str(e)}"
            )
    else:
        update_data = user_update.model_dump(exclude_unset=True)
    
    # Update user with all data
    updated_user = update_user(db, user_id, update_data)
    return updated_user


def deactivate_user_admin(
    db: Session,
    user_id: int,
    current_admin_id: int
) -> User:
    """Deactivate user account (Admin only) - includes validation."""
    if user_id == current_admin_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot deactivate your own account"
        )
    
    user = deactivate_user(db, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user


def activate_user_admin(db: Session, user_id: int) -> User:
    """Activate user account (Admin only) - includes validation."""
    user = activate_user(db, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user


def delete_user_admin(
    db: Session,
    user_id: int,
    current_admin_id: int
) -> dict:
    """Permanently delete user (Admin only) - includes validation."""
    if user_id == current_admin_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete your own account"
        )
    
    success = delete_user(db, user_id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    
    return {
        "message": "User deleted successfully",
        "user_id": user_id,
        "deleted": True
    }

def get_all_roles(db: Session) -> List[Dict[str, Any]]:
    """Get all roles."""
    roles = db.query(Role).all()
    return [
        {
            "role_id": r.role_id,
            "role_name": r.role_name,
            "description": r.description,
            "is_active": r.is_active
        }
        for r in roles
    ]


def create_role_admin(db: Session, role_name: str, description: str = "") -> Dict[str, Any]:
    """Create new role (Admin only)."""
    # Check if role already exists
    existing = db.query(Role).filter(Role.role_name == role_name).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Role '{role_name}' already exists"
        )
    
    from app.crud.auth import create_role
    role = create_role(db, role_name, description)
    
    return {
        "message": "Role created successfully",
        "role_id": role.role_id,
        "role_name": role.role_name,
        "description": role.description
    }


def get_user_roles(db: Session, user_id: int) -> Dict[str, Any]:
    """Get all roles assigned to user."""
    user = get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    
    roles = db.query(Role).join(UserRole).filter(UserRole.user_id == user_id).all()
    
    return {
        "user_id": user_id,
        "roles": [{"role_id": r.role_id, "role_name": r.role_name} for r in roles]
    }


def assign_role_to_user_admin(
    db: Session,
    user_id: int,
    role_id: int,
    current_admin_id: int
) -> Dict[str, Any]:
    """Assign role to user (Admin only)."""
    from app.crud.auth import assign_role_to_user as assign_role
    
    user = get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    
    role = db.query(Role).filter(Role.role_id == role_id).first()
    if not role:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Role not found")
    
    # Check if already assigned
    existing = db.query(UserRole).filter(
        UserRole.user_id == user_id,
        UserRole.role_id == role_id
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Role already assigned to user"
        )
    
    user_role = assign_role(db, user_id, role_id, current_admin_id)
    
    return {
        "message": "Role assigned successfully",
        "user_id": user_id,
        "role_id": role_id,
        "role_name": role.role_name
    }


def remove_role_from_user_admin(
    db: Session,
    user_id: int,
    role_id: int
) -> None:
    """Remove role from user (Admin only)."""
    user_role = db.query(UserRole).filter(
        UserRole.user_id == user_id,
        UserRole.role_id == role_id
    ).first()
    
    if not user_role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Role assignment not found"
        )
    
    db.delete(user_role)
    db.commit()



def get_all_scopes(db: Session) -> List[Dict[str, Any]]:
    """Get all scopes/permissions."""
    scopes = db.query(Scope).all()
    return [
        {
            "scope_id": s.scope_id,
            "scope_name": s.scope_name,
            "description": s.description
        }
        for s in scopes
    ]


def create_scope_admin(db: Session, scope_name: str, description: str = "") -> Dict[str, Any]:
    """Create new scope/permission (Admin only)."""
    # Check if scope already exists
    existing = db.query(Scope).filter(Scope.scope_name == scope_name).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Scope '{scope_name}' already exists"
        )
    
    from app.crud.auth import create_scope
    scope = create_scope(db, scope_name, description)
    
    return {
        "message": "Scope created successfully",
        "scope_id": scope.scope_id,
        "scope_name": scope.scope_name,
        "description": scope.description
    }


def get_role_scopes(db: Session, role_id: int) -> Dict[str, Any]:
    """Get all scopes assigned to role."""
    role = db.query(Role).filter(Role.role_id == role_id).first()
    if not role:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Role not found")
    
    scopes = db.query(Scope).join(RoleScope).filter(RoleScope.role_id == role_id).all()
    
    return {
        "role_id": role_id,
        "role_name": role.role_name,
        "scopes": [{"scope_id": s.scope_id, "scope_name": s.scope_name} for s in scopes]
    }


def assign_scope_to_role_admin(
    db: Session,
    role_id: int,
    scope_id: int
) -> Dict[str, Any]:
    """Assign scope to role (Admin only)."""
    from app.crud.auth import assign_scope_to_role
    
    role = db.query(Role).filter(Role.role_id == role_id).first()
    if not role:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Role not found")
    
    scope = db.query(Scope).filter(Scope.scope_id == scope_id).first()
    if not scope:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Scope not found")
    
    # Check if already assigned
    existing = db.query(RoleScope).filter(
        RoleScope.role_id == role_id,
        RoleScope.scope_id == scope_id
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Scope already assigned to role"
        )
    
    role_scope = assign_scope_to_role(db, role_id, scope_id)
    
    return {
        "message": "Scope assigned to role successfully",
        "role_id": role_id,
        "role_name": role.role_name,
        "scope_id": scope_id,
        "scope_name": scope.scope_name
    }


def remove_scope_from_role_admin(
    db: Session,
    role_id: int,
    scope_id: int
) -> None:
    """Remove scope from role (Admin only)."""
    role_scope = db.query(RoleScope).filter(
        RoleScope.role_id == role_id,
        RoleScope.scope_id == scope_id
    ).first()
    
    if not role_scope:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Scope assignment not found"
        )
    
    db.delete(role_scope)
    db.commit()



def get_address_by_id(db: Session, address_id: int) -> Optional[UserAddress]:
    """Get address by ID."""
    return db.query(UserAddress).filter(UserAddress.address_id == address_id).first()


def get_user_addresses(db: Session, user_id: int) -> List[UserAddress]:
    """Get all addresses for user."""
    return db.query(UserAddress).filter(UserAddress.user_id == user_id).all()


def get_default_address(db: Session, user_id: int) -> Optional[UserAddress]:
    """Get user's default address."""
    return db.query(UserAddress).filter(
        UserAddress.user_id == user_id,
        UserAddress.is_default == True
    ).first()


def create_address(
    db: Session,
    user_id: int,
    address_data: Dict[str, Any]
) -> UserAddress:
    """Create new address for user."""
    if address_data.get("is_default", False):
        db.query(UserAddress).filter(
            UserAddress.user_id == user_id,
            UserAddress.is_default == True
        ).update({"is_default": False})
    
    address = UserAddress(user_id=user_id, **address_data)
    db.add(address)
    db.commit()
    db.refresh(address)
    return address


def update_address(
    db: Session,
    address_id: int,
    update_data: Dict[str, Any]
) -> Optional[UserAddress]:
    """Update address."""
    address = get_address_by_id(db, address_id)
    if address:
        if update_data.get("is_default", False):
            db.query(UserAddress).filter(
                UserAddress.user_id == address.user_id,
                UserAddress.is_default == True
            ).update({"is_default": False})
        
        for field, value in update_data.items():
            if hasattr(address, field) and value is not None:
                setattr(address, field, value)
        db.commit()
        db.refresh(address)
    return address


def set_default_address(
    db: Session,
    user_id: int,
    address_id: int
) -> Optional[UserAddress]:
    """Set address as default for user."""
    db.query(UserAddress).filter(
        UserAddress.user_id == user_id,
        UserAddress.is_default == True
    ).update({"is_default": False})
    
    address = get_address_by_id(db, address_id)
    if address and address.user_id == user_id:
        address.is_default = True
        db.commit()
        db.refresh(address)
    return address


def delete_address(db: Session, address_id: int) -> bool:
    """Delete address."""
    address = get_address_by_id(db, address_id)
    if address:
        db.delete(address)
        db.commit()
        return True
    return False


# Add these to your ROLE MANAGEMENT section

def delete_role_admin(db: Session, role_id: int) -> dict:
    """Delete role permanently (Admin only)."""
    role = db.query(Role).filter(Role.role_id == role_id).first()
    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Role not found"
        )
    
    # Prevent deletion of critical roles
    if role.role_name in ["admin", "customer"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot delete system role '{role.role_name}'"
        )
    
    role_name = role.role_name
    db.delete(role)
    db.commit()
    
    return {
        "message": "Role deleted successfully",
        "role_id": role_id,
        "role_name": role_name,
        "deleted": True
    }


# Add these to your SCOPE MANAGEMENT section

def delete_scope_admin(db: Session, scope_id: int) -> dict:
    """Delete scope permanently (Admin only)."""
    scope = db.query(Scope).filter(Scope.scope_id == scope_id).first()
    if not scope:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Scope not found"
        )
    
    # Prevent deletion of critical scopes
    if scope.scope_name in ["read", "write", "delete", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot delete system scope '{scope.scope_name}'"
        )
    
    scope_name = scope.scope_name
    db.delete(scope)
    db.commit()
    
    return {
        "message": "Scope deleted successfully",
        "scope_id": scope_id,
        "scope_name": scope_name,
        "deleted": True
    }
