from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class RevokedToken(Base):
    """Revoked tokens table for both access and refresh tokens."""
    
    __tablename__ = "revoked_tokens"
    
    token_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    jti = Column(String(255), unique=True, nullable=False, index=True)
    user_id = Column(
        Integer,
        ForeignKey("users.user_id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    token_type = Column(String(20), nullable=False)  # 'access' or 'refresh'
    reason = Column(String(100), nullable=True)  # Why was it revoked? (rotation, logout, expired)
    revoked_by_jti = Column(String(255), nullable=True)  # Which token caused this revocation
    revoked_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="revoked_tokens")


class RefreshTokenFamily(Base):
    """
    Refresh token family for rotation and reuse detection.
    Each login creates a new family. Token rotation continues the family.
    """
    
    __tablename__ = "refresh_token_families"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    family_id = Column(String(255), unique=True, nullable=False, index=True)  # UUID
    user_id = Column(
        Integer,
        ForeignKey("users.user_id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    current_jti = Column(String(255), unique=True, nullable=False, index=True)  # Current valid JTI
    browser_info = Column(String(500), nullable=True)  # User agent for device tracking
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    last_rotated_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="refresh_token_families")


class Role(Base):
    """Roles table for RBAC."""
    
    __tablename__ = "roles"
    
    role_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    role_name = Column(String(50), unique=True, nullable=False, index=True)
    description = Column(String(255))
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )
    
    # Relationships
    user_roles = relationship(
        "UserRole",
        back_populates="role",
        cascade="all, delete",
        passive_deletes=True
    )
    role_scopes = relationship(
        "RoleScope",
        back_populates="role",
        cascade="all, delete",
        passive_deletes=True
    )


class Scope(Base):
    """Scopes/Permissions table for RBAC."""
    
    __tablename__ = "scopes"
    
    scope_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    scope_name = Column(String(100), unique=True, nullable=False, index=True)
    description = Column(String(255))
    
    # Relationships
    role_scopes = relationship(
        "RoleScope",
        back_populates="scope",
        cascade="all, delete",
        passive_deletes=True
    )


class UserRole(Base):
    """User-Role mapping table."""
    
    __tablename__ = "user_roles"
    
    user_role_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(
        Integer,
        ForeignKey("users.user_id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    role_id = Column(
        Integer,
        ForeignKey("roles.role_id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    assigned_by = Column(Integer, ForeignKey("users.user_id", ondelete="SET NULL"))
    is_active = Column(Boolean, default=True, nullable=False)
    assigned_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    # Relationships
    user = relationship("User", foreign_keys=[user_id], back_populates="user_roles")
    role = relationship("Role", back_populates="user_roles")
    assigned_by_user = relationship("User", foreign_keys=[assigned_by])


class RoleScope(Base):
    """Role-Scope mapping table."""
    
    __tablename__ = "role_scopes"
    
    role_scope_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    role_id = Column(
        Integer,
        ForeignKey("roles.role_id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    scope_id = Column(
        Integer,
        ForeignKey("scopes.scope_id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    granted_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    # Relationships
    role = relationship("Role", back_populates="role_scopes")
    scope = relationship("Scope", back_populates="role_scopes")
