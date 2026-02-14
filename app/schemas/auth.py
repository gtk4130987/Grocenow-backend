from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field, field_validator
from datetime import datetime
from fastapi import Form
import re


# ============================================================================
# TOKEN SCHEMAS
# ============================================================================

class Token(BaseModel):
    """Token response schema - access token in body, refresh in cookie."""
    access_token: str
    token_type: str = "bearer"
    expires_in: int  # seconds


class RefreshTokenResponse(BaseModel):
    """Refresh token response with both tokens."""
    access_token: str
    refresh_token: str  # ✨ Include refresh token in response
    token_type: str = "bearer"
    expires_in: int  # seconds


class TokenPayload(BaseModel):
    """JWT token payload schema for validation."""
    sub: str
    user_id: int
    scopes: List[str] = []
    exp: Optional[int] = None
    iat: Optional[int] = None
    type: str  # 'access' or 'refresh'
    jti: Optional[str] = None
    family_id: Optional[str] = None  # For refresh tokens


# ============================================================================
# AUTHENTICATION SCHEMAS
# ============================================================================

class UserSignup(BaseModel):
    email: EmailStr = Field(...)
    password: str = Field(...)
    first_name: str = Field(...)
    last_name: str = Field(...)
    phone_number: Optional[str] = Field(None)
    
    @classmethod
    def as_form(
        cls,
        email: EmailStr = Form(...),
        password: str = Form(...),
        first_name: str = Form(...),
        last_name: str = Form(...),
        phone_number: Optional[str] = Form(None)
    ):
        return cls(
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name,
            phone_number=phone_number
        )

    @field_validator("email")
    @classmethod
    def validate_email(cls, v: str) -> str:
        # Additional regex check if needed, EmailStr does basic validation
        if not re.match(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$", v):
            raise ValueError("Invalid email format")
        return v

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        if not re.search(r"[A-Z]", v):
            raise ValueError("Password must contain at least one uppercase letter")
        if not re.search(r"[a-z]", v):
            raise ValueError("Password must contain at least one lowercase letter")
        if not re.search(r"\d", v):
            raise ValueError("Password must contain at least one digit")
        if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", v):
            raise ValueError("Password must contain at least one special character")
        return v

    @field_validator("phone_number")
    @classmethod
    def validate_phone(cls, v: Optional[str]) -> Optional[str]:
        if v and not re.match(r"^\+?[1-9]\d{9,14}$", v):
            raise ValueError("Invalid phone number format")
        return v




class ChangePassword(BaseModel):
    """Change password request schema."""
    old_password: str
    new_password: str = Field(..., min_length=8, max_length=100)
    
    @field_validator("new_password")
    @classmethod
    def validate_new_password(cls, v: str, info) -> str:
        """Validate new password strength."""
        if not re.search(r"[A-Z]", v):
            raise ValueError("Password must contain at least one uppercase letter")
        if not re.search(r"[a-z]", v):
            raise ValueError("Password must contain at least one lowercase letter")
        if not re.search(r"\d", v):
            raise ValueError("Password must contain at least one digit")
        if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", v):
            raise ValueError("Password must contain at least one special character")
        
        # Check if old and new passwords are the same
        old_password = info.data.get("old_password")
        if old_password and v == old_password:
            raise ValueError("New password must be different from old password")
        
        return v


# ============================================================================
# SESSION MANAGEMENT SCHEMAS
# ============================================================================

class SessionResponse(BaseModel):
    """Active session/device response."""
    family_id: str
    browser_info: Optional[str] = None
    created_at: datetime
    last_rotated_at: datetime
    
    model_config = {"from_attributes": True}


class ActiveSessionsResponse(BaseModel):
    """List of active sessions response."""
    active_sessions: List[SessionResponse]


# ============================================================================
# ROLE SCHEMAS
# ============================================================================

class RoleCreate(BaseModel):
    """Role creation schema."""
    role_name: str = Field(..., min_length=1, max_length=50)
    description: Optional[str] = Field(None, max_length=255)


class RoleUpdate(BaseModel):
    """Role update schema."""
    role_name: Optional[str] = Field(None, min_length=1, max_length=50)
    description: Optional[str] = Field(None, max_length=255)
    is_active: Optional[bool] = None


class RoleResponse(BaseModel):
    """Role response schema."""
    role_id: int
    role_name: str
    description: Optional[str]
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    model_config = {"from_attributes": True}


class UserRoleResponse(BaseModel):
    """User role assignment response."""
    user_role_id: int
    user_id: int
    role_id: int
    assigned_by: Optional[int]
    is_active: bool
    assigned_at: datetime
    
    model_config = {"from_attributes": True}


# ============================================================================
# SCOPE SCHEMAS
# ============================================================================

class ScopeCreate(BaseModel):
    """Scope creation schema."""
    scope_name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=255)


class ScopeUpdate(BaseModel):
    """Scope update schema."""
    scope_name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=255)


class ScopeResponse(BaseModel):
    """Scope response schema."""
    scope_id: int
    scope_name: str
    description: Optional[str]
    
    model_config = {"from_attributes": True}


class RoleScopeResponse(BaseModel):
    """Role scope assignment response."""
    role_scope_id: int
    role_id: int
    scope_id: int
    granted_at: datetime
    
    model_config = {"from_attributes": True}


# ============================================================================
# ROLE & SCOPE ASSIGNMENT SCHEMAS
# ============================================================================

class AssignRole(BaseModel):
    """Assign role to user schema."""
    user_id: int = Field(..., gt=0)
    role_id: int = Field(..., gt=0)


class RemoveRole(BaseModel):
    """Remove role from user schema."""
    user_id: int = Field(..., gt=0)
    role_id: int = Field(..., gt=0)


class AssignScope(BaseModel):
    """Assign scope to role schema."""
    role_id: int = Field(..., gt=0)
    scope_id: int = Field(..., gt=0)


class RemoveScope(BaseModel):
    """Remove scope from role schema."""
    role_id: int = Field(..., gt=0)
    scope_id: int = Field(..., gt=0)


# ============================================================================
# USER WITH ROLES & SCOPES SCHEMA
# ============================================================================

class UserWithRolesResponse(BaseModel):
    """User with roles and scopes."""
    user_id: int
    email: EmailStr
    first_name: str
    last_name: str
    is_active: bool
    roles: List[str] = []
    scopes: List[str] = []
    
    model_config = {"from_attributes": True}


class LoginRequest(BaseModel):
    """Simple JSON login request."""
    email: EmailStr
    password: str