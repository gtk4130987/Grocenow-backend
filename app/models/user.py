from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean, Numeric, Index, CheckConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class User(Base):
    """Users table."""
    
    __tablename__ = "users"
    
    user_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    phone_number = Column(String(20), unique=True, index=True)
    profile_image = Column(String(500))
    is_active = Column(Boolean, default=True, nullable=False)
    last_login = Column(DateTime(timezone=True))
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
        foreign_keys="UserRole.user_id",
        back_populates="user",
        cascade="all, delete",
        passive_deletes=True
    )
    revoked_tokens = relationship(
        "RevokedToken",
        back_populates="user",
        cascade="all, delete",
        passive_deletes=True
    )
    refresh_token_families = relationship(
        "RefreshTokenFamily",
        back_populates="user",
        cascade="all, delete",
        passive_deletes=True
    )
    addresses = relationship(
        "UserAddress",
        back_populates="user",
        cascade="all, delete",
        passive_deletes=True
    )
    cart_groups = relationship(
        "CartGroup",
        back_populates="user",
        cascade="all, delete",
        passive_deletes=True
    )
    wishlist_groups = relationship(
        "WishlistGroup",
        back_populates="user",
        cascade="all, delete",
        passive_deletes=True
    )
    orders = relationship(
        "Order",
        back_populates="user",
        cascade="all, delete",
        passive_deletes=True
    )


class UserAddress(Base):
    """User addresses table."""
    
    __tablename__ = "user_addresses"
    
    address_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(
        Integer,
        ForeignKey("users.user_id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    address_type = Column(String(50), nullable=False)  # home, work, other
    full_name = Column(String(200), nullable=False)
    phone_number = Column(String(20), nullable=False)
    address_line1 = Column(String(255), nullable=False)
    address_line2 = Column(String(255))
    city = Column(String(100), nullable=False)
    state = Column(String(100), nullable=False)
    postal_code = Column(String(20), nullable=False)
    country_code = Column(String(5), default="IN", nullable=False)
    latitude = Column(Numeric(10, 8))
    longitude = Column(Numeric(11, 8))
    is_default = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )
    
    # Relationships
    user = relationship("User", back_populates="addresses")
    
    # Partial unique index: only one default address per user
    __table_args__ = (
        Index(
            'idx_user_default_address',
            'user_id',
            unique=True,
            postgresql_where=(Column('is_default') == True)
        ),
    )
