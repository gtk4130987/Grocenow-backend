from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Numeric
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class CartGroup(Base):
    """Cart groups table."""
    
    __tablename__ = "cart_groups"
    
    cart_group_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(
        Integer,
        ForeignKey("users.user_id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    group_name = Column(String(100), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )
    
    # Relationships
    user = relationship("User", back_populates="cart_groups")
    cart_items = relationship(
        "CartItem",
        back_populates="cart_group",
        cascade="all, delete",
        passive_deletes=True
    )


class CartItem(Base):
    """Cart items table."""
    
    __tablename__ = "cart_items"
    
    cart_item_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    cart_group_id = Column(
        Integer,
        ForeignKey("cart_groups.cart_group_id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    variant_id = Column(
        Integer,
        ForeignKey("product_variants.variant_id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    quantity = Column(Integer, default=1, nullable=False)
    unit_price = Column(Numeric(10, 2), nullable=False)
    sub_total = Column(Numeric(10, 2), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )
    
    # Relationships
    cart_group = relationship("CartGroup", back_populates="cart_items")
    variant = relationship("ProductVariant", back_populates="cart_items")
