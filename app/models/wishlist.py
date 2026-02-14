from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class WishlistGroup(Base):
    """Wishlist groups table."""
    
    __tablename__ = "wishlist_groups"
    
    wishlist_group_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(
        Integer,
        ForeignKey("users.user_id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    group_name = Column(String(100), nullable=False)
    is_default = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )
    
    # Relationships
    user = relationship("User", back_populates="wishlist_groups")
    wishlist_items = relationship(
        "WishlistItem",
        back_populates="wishlist_group",
        cascade="all, delete",
        passive_deletes=True
    )


class WishlistItem(Base):
    """Wishlist items table."""
    
    __tablename__ = "wishlist_items"
    
    wishlist_item_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    wishlist_group_id = Column(
        Integer,
        ForeignKey("wishlist_groups.wishlist_group_id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    variant_id = Column(
        Integer,
        ForeignKey("product_variants.variant_id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )
    
    # Relationships
    wishlist_group = relationship("WishlistGroup", back_populates="wishlist_items")
    variant = relationship("ProductVariant", back_populates="wishlist_items")
