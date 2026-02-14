from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean, Numeric, Text, Index
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class Category(Base):
    """Product categories table."""
    
    __tablename__ = "categories"
    
    category_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(100), unique=True, nullable=False, index=True)
    description = Column(Text)
    image_url = Column(String(500))
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )
    
    # Relationships
    subcategories = relationship(
        "SubCategory",
        back_populates="category",
        cascade="all, delete",
        passive_deletes=True
    )
    products = relationship(
        "Product",
        back_populates="category",
        cascade="all, delete",
        passive_deletes=True
    )


class SubCategory(Base):
    """Product subcategories table."""
    
    __tablename__ = "subcategories"
    
    subcategory_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    category_id = Column(
        Integer,
        ForeignKey("categories.category_id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    name = Column(String(100), nullable=False, index=True)
    description = Column(Text)
    image_url = Column(String(500))
    hsn_code = Column(String(20))
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )
    
    # Relationships
    category = relationship("Category", back_populates="subcategories")
    products = relationship(
        "Product",
        back_populates="subcategory",
        cascade="all, delete",
        passive_deletes=True
    )


class Brand(Base):
    """Product brands table."""
    
    __tablename__ = "brands"
    
    brand_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(100), unique=True, nullable=False, index=True)
    description = Column(Text)
    logo_url = Column(String(500))
    website_url = Column(String(500))
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )
    
    # Relationships
    products = relationship(
        "Product",
        back_populates="brand",
        cascade="all, delete",
        passive_deletes=True
    )


class Product(Base):
    """Products table."""
    
    __tablename__ = "products"
    
    product_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    category_id = Column(
        Integer,
        ForeignKey("categories.category_id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    subcategory_id = Column(
        Integer,
        ForeignKey("subcategories.subcategory_id", ondelete="SET NULL"),
        index=True
    )
    brand_id = Column(
        Integer,
        ForeignKey("brands.brand_id", ondelete="SET NULL"),
        index=True
    )
    name = Column(String(255), nullable=False, index=True)
    description = Column(Text)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )
    
    # Relationships
    category = relationship("Category", back_populates="products")
    subcategory = relationship("SubCategory", back_populates="products")
    brand = relationship("Brand", back_populates="products")
    variants = relationship(
        "ProductVariant",
        back_populates="product",
        cascade="all, delete",
        passive_deletes=True
    )
    images = relationship(
    "ProductImage",
    back_populates="product",
    cascade="all, delete",
    passive_deletes=True
)


class ProductVariant(Base):
    """Product variants table."""
    
    __tablename__ = "product_variants"
    
    variant_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    product_id = Column(
        Integer,
        ForeignKey("products.product_id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    variant_name = Column(String(100), nullable=False, index=True)
    price = Column(Numeric(10, 2), nullable=False)
    cost_price = Column(Numeric(10, 2))
    quantity = Column(Integer, default=0, nullable=False)
    barcode = Column(String(50), unique=True, index=True)
    hsn_code = Column(String(20))
    gst_rate = Column(Numeric(5, 2), default=0, nullable=False)
    is_default = Column(Boolean, default=False, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )
    
    # Relationships (ONLY to cart and wishlist, NOT to OrderItem)
    product = relationship("Product", back_populates="variants")
    cart_items = relationship(
        "CartItem",
        back_populates="variant",
        cascade="all, delete",
        passive_deletes=True
    )
    wishlist_items = relationship(
        "WishlistItem",
        back_populates="variant",
        cascade="all, delete",
        passive_deletes=True
    )
    # REMOVED: order_items relationship to avoid circular imports


class ProductImage(Base):
    """Product images table (for future use)."""
    
    __tablename__ = "product_images"
    
    image_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    product_id = Column(
        Integer,
        ForeignKey("products.product_id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    image_url = Column(String(500), nullable=False)
    is_primary = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    # Relationships
    product = relationship("Product")
