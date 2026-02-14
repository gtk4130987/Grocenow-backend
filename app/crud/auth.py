from typing import Optional
from sqlalchemy.orm import Session
from app.models.user import User
from app.models.auth import Role, Scope, UserRole, RoleScope, RevokedToken, RefreshTokenFamily
from app.core.security import get_password_hash, verify_password
from datetime import datetime
from app.schemas.auth import Token, UserSignup
from app.schemas.user import UserResponse
from fastapi import UploadFile, HTTPException, status
import logging
from app.utils.github_storage import github_storage
from app.utils.github_storage import generate_unique_filename
from app.models import Role
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, status, Response, Request, Cookie, Form, UploadFile, File
from app.core.config import settings
from app.core.security import create_access_token, create_refresh_token, decode_token
from app.models.auth import UserRole, RoleScope, Scope
import logging
import secrets  
import string 
import re
from datetime import datetime
from sqlalchemy.orm import Session
from fastapi import HTTPException, status


# User Signup
async def signup_user(
    db: Session,
    email: str,
    password: str,
    first_name: str,
    last_name: str,
    phone_number: Optional[str] = None,
    profile_image: Optional[UploadFile] = None,
    logger: Optional[logging.Logger] = None
) -> User:
    # Validate inputs
    try:
        UserSignup.validate_email(email)
        UserSignup.validate_password(password)
        UserSignup.validate_phone(phone_number)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(e))

    # Existence checks
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")

    if phone_number and db.query(User).filter(User.phone_number == phone_number).first():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Phone number already registered")

    # Create user record
    hashed_password = get_password_hash(password)
    user = User(
        email=email,
        password_hash=hashed_password,
        first_name=first_name,
        last_name=last_name,
        phone_number=phone_number,
        is_active=True
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    # Handle profile image upload if present
    if profile_image:
        allowed_exts = ["jpg", "jpeg", "png", "gif", "webp"]
        ext = profile_image.filename.split(".")[-1].lower()
        if ext not in allowed_exts:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid file type. Allowed: {', '.join(allowed_exts)}"
            )
        contents = await profile_image.read()
        filename = generate_unique_filename(profile_image.filename, "users", user.user_id)
        image_url = github_storage.upload_image(contents, filename, folder="users")
        if image_url:
            user.profile_image = image_url
            db.commit()
            db.refresh(user)
        else:
            if logger:
                logger.warning(f"Profile image upload failed for user {user.user_id}")

    # Assign customer role if exists
    customer_role = db.query(Role).filter(Role.role_name == "customer").first()

    if customer_role:
        # Assuming assign_role_to_user is implemented similarly here
        assign_role_to_user(db, user.user_id, customer_role.role_id, assigned_by=user.user_id)
        if logger:
            logger.info(f"Customer role assigned to user {user.user_id}")

    return user


# User Login
def create_login_response(
    user: User,
    db: Session,
    response: Response,
    request: Request
) -> dict:
    """Create login response with tokens."""
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")

    scopes = get_user_scopes(db, user.user_id)

    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token,_ = create_access_token(
        data={
            "sub": user.email,
            "user_id": user.user_id,
            "scopes": scopes
        },
        expires_delta=access_token_expires
    )

    refresh_token_expires = timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    refresh_token, refresh_jti, family_id = create_refresh_token(
        data={"sub": user.email, "user_id": user.user_id},
        family_id=None,
        expires_delta=refresh_token_expires
    )

    browser_info = request.headers.get("user-agent", "Unknown")
    create_refresh_token_family(
        db=db,
        user_id=user.user_id,
        jti=refresh_jti,
        family_id=family_id,
        expires_at=datetime.utcnow() + refresh_token_expires,
        browser_info=browser_info
    )
    set_refresh_token_cookie(response, refresh_token)
    update_last_login(db, user.user_id)
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    }
    
# User Login - Helper   
def set_refresh_token_cookie(response: Response, refresh_token: str):
    """Set refresh token in HttpOnly cookie."""
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=False,
        samesite="lax",
        max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60,
        path="/"
    )
       
# User Login - Helper      
def create_refresh_token_family(
    db,
    user_id: int,
    family_id: str,
    jti: str,
    expires_at,
    browser_info=None  # <- Add this
):
    family = RefreshTokenFamily(
        user_id=user_id,
        family_id=family_id,
        current_jti=jti,
        expires_at=expires_at,
        browser_info=browser_info  # <- Add this if your model has browser_info column
    )
    db.add(family)
    db.commit()
    db.refresh(family)
    return family

# User Login - Helper
def authenticate_user(db: Session, email: str, password: str) -> User:
    """Authenticate user by email and password. Raises 404/401 for errors."""
    user = get_user_by_email(db, email)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
    if not verify_password(password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect password.")
    return user


# User Login - Helper
def update_last_login(db: Session, user_id: int) -> None:
    """Update user's last login timestamp."""
    user = get_user_by_id(db, user_id)
    if user:
        user.last_login = datetime.utcnow()
        db.commit()
        
# User Login - Helper
def get_user_by_id(db: Session, user_id: int) -> Optional[User]:
    """Get user by ID."""
    return db.query(User).filter(User.user_id == user_id).first()

# Refresh token 
def refresh_token(db, response, refresh_token: Optional[str]):
    if not refresh_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token not found in cookie. Please login first.",
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    try:
        payload = decode_token(refresh_token)
        
        if payload.get("type") != "refresh":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token type"
            )
        
        jti = payload.get("jti")
        family_id = payload.get("family_id")
        user_id = payload.get("user_id")
        exp_timestamp = payload.get("exp")
        
        if not jti or not family_id or not user_id or not exp_timestamp:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token payload"
            )
        
        if is_token_revoked(db, jti):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Refresh token has been revoked"
            )
        
        is_valid = validate_refresh_token_in_family(db, jti, family_id)
        
        if not is_valid:
            revoke_token_family(db, family_id, user_id)
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token reuse detected - all sessions revoked. Please login again."
            )
        
        user = get_user_by_id(db, user_id)
        if not user or not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found or inactive"
            )
        
        scopes = get_user_scopes(db, user.user_id)
        
        access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        new_access_token, _ = create_access_token(
            data={
                "sub": user.email,
                "user_id": user.user_id,
                "scopes": scopes
            },
            expires_delta=access_token_expires
        )
        
        refresh_token_expires = timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
        new_refresh_token, new_refresh_jti, _ = create_refresh_token(
            data={
                "sub": user.email,
                "user_id": user.user_id
            },
            family_id=family_id,
            expires_delta=refresh_token_expires
        )
        
        update_refresh_token_family(db, family_id, new_refresh_jti)
        
        expires_at = datetime.fromtimestamp(exp_timestamp)
        revoke_token(
            db=db,
            jti=jti,
            user_id=user_id,
            token_type="refresh",
            expires_at=expires_at,
            reason="rotation",
            revoked_by_jti=new_refresh_jti
        )
        
        set_refresh_token_cookie(response, new_refresh_token)
        
        return {
            "access_token": new_access_token,
            "token_type": "bearer",
            "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid refresh token: {str(e)}"
        )

# Refresh token - Helper
def is_token_revoked(db: Session, jti: str) -> bool:
    """Check if token is revoked."""
    revoked = db.query(RevokedToken).filter(RevokedToken.jti == jti).first()
    return revoked is not None

# Refresh token - Helper
def validate_refresh_token_in_family(db, jti: str, family_id: str) -> bool:
    family = db.query(RefreshTokenFamily).filter(RefreshTokenFamily.family_id == family_id).first()
    if not family:
        return False
    return family.current_jti == jti

# Refresh token - Helper
def revoke_token_family(db: Session, family_id: str, reason: str = "rotation_detected") -> bool:
    """Revoke entire token family (security breach detected)."""
    family = db.query(RefreshTokenFamily).filter(
        RefreshTokenFamily.family_id == family_id
    ).first()
    
    if family:
        family.is_revoked = True
        family.revoked_at = datetime.utcnow()
        db.commit()
        return True
    
    return False

# Refresh token - Helper
def get_user_scopes(db, user_id: int):
    """Get the user's scope"""
    user_roles = db.query(UserRole).filter(UserRole.user_id == user_id).all()
    scopes_set = set()
    for user_role in user_roles:
        role_scopes = db.query(RoleScope).filter(RoleScope.role_id == user_role.role_id).all()
        for rs in role_scopes:
            scope = db.query(Scope).filter(Scope.scope_id == rs.scope_id).first()
            if scope:
                scopes_set.add(scope.scope_name)
    return list(scopes_set)

# Refresh token - Helper
def update_refresh_token_family(
    db: Session,
    family_id: str,
    new_jti: str
) -> Optional[RefreshTokenFamily]:
    """Update refresh token family with new JTI."""
    family = db.query(RefreshTokenFamily).filter(
        RefreshTokenFamily.family_id == family_id
    ).first()
    
    if family:
        family.current_jti = new_jti
        family.rotated_at = datetime.utcnow()
        db.commit()
        db.refresh(family)
    
    return family

# Refresh token - Helper
def revoke_token(
    db: Session,
    jti: str,
    user_id: int,
    token_type: str,
    expires_at: datetime,
    reason: str = "user_logout"
) -> RevokedToken:
    """Revoke a token."""
    revoked = RevokedToken(
        jti=jti,
        user_id=user_id,
        token_type=token_type,
        revoked_at=datetime.utcnow(),
        expires_at=expires_at,
        reason=reason
    )
    db.add(revoked)
    db.commit()
    db.refresh(revoked)
    return revoked

# User Logout
def logout_user(
    db: Session,
    response: Response,
    current_user: User,
    access_token: str,
    refresh_token: Optional[str] = None
) -> dict:
    """
    Business logic for logout (single device).
    Revokes access token and refresh token family.
    """
    try:
        # Decode and revoke access token
        payload = decode_token(access_token)
        access_jti = payload.get("jti")
        exp_timestamp = payload.get("exp")
        
        if access_jti and exp_timestamp:
            expires_at = datetime.fromtimestamp(exp_timestamp)
            revoke_token(
                db=db,
                jti=access_jti,
                user_id=current_user.user_id,
                token_type="access",
                expires_at=expires_at,
                reason="logout",
                revoked_by_jti=access_jti
            )
        
        # Revoke refresh token family if present
        if refresh_token:
            try:
                refresh_payload = decode_token(refresh_token)
                family_id = refresh_payload.get("family_id")
                
                if family_id:
                    family = db.query(RefreshTokenFamily).filter(
                        RefreshTokenFamily.family_id == family_id
                    ).first()
                    if family:
                        family.is_active = False
                        db.commit()
            except Exception as e:
                logger.warning(f"Could not revoke refresh token: {str(e)}")
        
        # Delete refresh token cookie
        delete_refresh_token_cookie(response)
        
        return {
            "message": "Successfully logged out",
            "detail": "Access token and refresh token have been revoked"
        }
    
    except Exception as e:
        logger.error(f"Logout error: {str(e)}")
        delete_refresh_token_cookie(response)
        return {"message": "Logged out"}




def delete_refresh_token_cookie(response: Response) -> None:
    """Delete refresh token cookie."""
    response.delete_cookie(
        key="refresh_token",
        path="/",
        httponly=True,
        secure=False,
        samesite="lax"
    )

def revoke_all_user_tokens(db: Session, user_id: int) -> int:
    """
    Revoke all active refresh token families for a user (logout from all devices).
    Returns count of sessions revoked.
    """
    families = db.query(RefreshTokenFamily).filter(
        RefreshTokenFamily.user_id == user_id,
        RefreshTokenFamily.is_active == True
    ).all()
    
    count = 0
    for family in families:
        family.is_active = False
        count += 1
    
    db.commit()
    return count


def delete_refresh_token_cookie(response: Response) -> None:
    """Delete refresh token cookie."""
    response.delete_cookie(
        key="refresh_token",
        path="/",
        httponly=True,
        secure=False,
        samesite="lax"
    )


def get_user_active_sessions(db: Session, user_id: int):
    """Get all active refresh token families (sessions) for a user."""
    return db.query(RefreshTokenFamily).filter(
        RefreshTokenFamily.user_id == user_id,
        RefreshTokenFamily.is_active == True
    ).all()


def revoke_token(
    db: Session,
    jti: str,
    user_id: int,
    token_type: str,
    expires_at: datetime,
    reason: str = "user_logout",
    revoked_by_jti: Optional[str] = None
) -> RevokedToken:
    """Revoke a token by adding it to revoked tokens table."""
    revoked = RevokedToken(
        jti=jti,
        user_id=user_id,
        token_type=token_type,
        revoked_at=datetime.utcnow(),
        expires_at=expires_at,
        reason=reason,
        revoked_by_jti=revoked_by_jti
    )
    db.add(revoked)
    db.commit()
    db.refresh(revoked)
    return revoked



def get_role_by_name(db: Session, role_name: str) -> Optional[Role]:
    """Get role by name."""
    return db.query(Role).filter(Role.role_name == role_name).first()

def get_scope_by_name(db: Session, scope_name: str) -> Optional[Scope]:
    """Get scope by name."""
    return db.query(Scope).filter(Scope.scope_name == scope_name).first()

def create_role(db: Session, role_name: str, description: str = "") -> Role:
    """Create new role."""
    role = Role(role_name=role_name, description=description)
    db.add(role)
    db.commit()
    db.refresh(role)
    return role

def create_scope(db: Session, scope_name: str, description: str = "") -> Scope:
    """Create new scope."""
    scope = Scope(scope_name=scope_name, description=description)
    db.add(scope)
    db.commit()
    db.refresh(scope)
    return scope

def assign_role_to_user(
    db: Session,
    user_id: int,
    role_id: int,
    assigned_by: int
) -> UserRole:
    """Assign role to user."""
    user_role = UserRole(
        user_id=user_id,
        role_id=role_id,
        assigned_by=assigned_by
    )
    db.add(user_role)
    db.commit()
    db.refresh(user_role)
    return user_role

def assign_scope_to_role(db: Session, role_id: int, scope_id: int) -> RoleScope:
    """Assign scope to role."""
    role_scope = RoleScope(role_id=role_id, scope_id=scope_id)
    db.add(role_scope)
    db.commit()
    db.refresh(role_scope)
    return role_scope




otp_storage = {}


async def generate_password_reset_otp(
    db: Session,
    email: str,
    logger
) -> dict:
    """Generate 6-digit OTP and send to user's email."""
    from app.utils.email import send_otp_email
    
    # Check if user exists
    user = db.query(User).filter(User.email == email).first()
    if not user:
        # Don't reveal if email exists or not (security best practice)
        return {
            "message": "If the email is registered, you will receive an OTP shortly.",
            "detail": "Check your email for the 6-digit OTP code"
        }
    
    # Generate 6-digit OTP
    otp = ''.join(secrets.choice(string.digits) for _ in range(6))
    
    # Store OTP with expiry (2 minutes)
    expiry_time = datetime.now() + timedelta(minutes=5)
    otp_storage[email] = {
        "otp": otp,
        "expiry": expiry_time,
        "attempts": 0
    }
    
    # Send OTP via email
    try:
        await send_otp_email(
            to_email=email,
            otp_code=otp,
            user_name=user.first_name
        )
        logger.info(f"OTP sent to {email}")
    except Exception as e:
        logger.error(f"Failed to send OTP email: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send OTP email. Please try again."
        )
    
    return {
        "message": "OTP sent successfully",
        "detail": "Check your email for the 6-digit OTP code. Valid for 2 minutes.",
        "email": email
    }





def validate_password_strength(password: str) -> dict:
    """
    Validate password strength requirements.
    
    Requirements:
    - Minimum 8 characters
    - At least one uppercase letter (A-Z)
    - At least one lowercase letter (a-z)
    - At least one number (0-9)
    - At least one special character (!@#$%^&*()_+-=[]{}|;:,.<>?)
    
    Returns:
        dict with 'valid' (bool) and 'errors' (list of error messages)
    """
    errors = []
    
    # Check minimum length
    if len(password) < 8:
        errors.append("Password must be at least 8 characters long")
    
    # Check maximum length (optional, recommended for security)
    if len(password) > 128:
        errors.append("Password must not exceed 128 characters")
    
    # Check for uppercase letter
    if not re.search(r'[A-Z]', password):
        errors.append("Password must contain at least one uppercase letter (A-Z)")
    
    # Check for lowercase letter
    if not re.search(r'[a-z]', password):
        errors.append("Password must contain at least one lowercase letter (a-z)")
    
    # Check for digit
    if not re.search(r'\d', password):
        errors.append("Password must contain at least one number (0-9)")
    
    # Check for special character
    if not re.search(r'[!@#$%^&*()_+\-=\[\]{}|;:,.<>?]', password):
        errors.append("Password must contain at least one special character (!@#$%^&*()_+-=[]{}|;:,.<>?)")
    
    return {
        "valid": len(errors) == 0,
        "errors": errors
    }


def reset_password_with_otp(
    db: Session,
    email: str,
    otp: str,
    new_password: str,
    confirm_password: str
) -> dict:
    """Reset password using OTP verification with password strength validation."""
    from app.core.security import get_password_hash
    
    # Validate passwords match
    if new_password != confirm_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Passwords do not match"
        )
    
    # ✅ Validate password strength
    password_validation = validate_password_strength(new_password)
    if not password_validation["valid"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "message": "Password does not meet strength requirements",
                "errors": password_validation["errors"]
            }
        )
    
    # Check if OTP exists for this email
    if email not in otp_storage:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No OTP found. Please request a new OTP."
        )
    
    otp_data = otp_storage[email]
    
    # Check OTP expiry
    if datetime.now() > otp_data["expiry"]:
        del otp_storage[email]
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="OTP has expired. Please request a new OTP."
        )
    
    # Check attempt limit (max 3 attempts)
    if otp_data["attempts"] >= 3:
        del otp_storage[email]
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many failed attempts. Please request a new OTP."
        )
    
    # Verify OTP
    if otp_data["otp"] != otp:
        otp_data["attempts"] += 1
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid OTP. {3 - otp_data['attempts']} attempts remaining."
        )
    
    # Get user
    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Update password
    user.password_hash = get_password_hash(new_password)
    user.updated_at = datetime.now()
    
    # Revoke all existing tokens for security
    revoke_all_user_tokens(db, user.user_id)
    
    db.commit()
    
    # Clear OTP from storage
    del otp_storage[email]
    
    return {
        "message": "Password reset successfully",
        "detail": "Please login with your new password. All existing sessions have been logged out."
    }
