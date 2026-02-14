from typing import Optional, List
from pydantic import BaseModel, Field
from datetime import datetime
from decimal import Decimal

# ============================================================================
# IMAGE SCHEMAS
# ============================================================================

class ProductImageResponse(BaseModel):
    """Product image response schema."""
    image_id: int
    image_url: str
    is_primary: bool
    
    model_config = {"from_attributes": True}

# ============================================================================
# CATEGORY SCHEMAS
# ============================================================================

class CategoryCreate(BaseModel):
    """Category creation schema."""
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None
    image_url: Optional[str] = None

class CategoryResponse(BaseModel):
    """Category response schema."""
    category_id: int
    name: str
    description: Optional[str]
    image_url: Optional[str]
    is_active: bool
    created_at: datetime
    
    model_config = {"from_attributes": True}

# ============================================================================
# SUBCATEGORY SCHEMAS
# ============================================================================

class SubCategoryCreate(BaseModel):
    """Subcategory creation schema."""
    category_id: int
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None
    image_url: Optional[str] = None
    hsn_code: Optional[str] = Field(None, max_length=20)

class SubCategoryResponse(BaseModel):
    """Subcategory response schema."""
    subcategory_id: int
    category_id: int
    name: str
    description: Optional[str]
    image_url: Optional[str]
    hsn_code: Optional[str]
    is_active: bool
    created_at: datetime
    
    model_config = {"from_attributes": True}

# ============================================================================
# BRAND SCHEMAS
# ============================================================================

class BrandCreate(BaseModel):
    """Brand creation schema."""
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None
    logo_url: Optional[str] = None
    website_url: Optional[str] = None

class BrandResponse(BaseModel):
    """Brand response schema."""
    brand_id: int
    name: str
    description: Optional[str]
    logo_url: Optional[str]
    website_url: Optional[str]
    is_active: bool
    created_at: datetime
    
    model_config = {"from_attributes": True}

# ============================================================================
# VARIANT SCHEMAS
# ============================================================================

class ProductVariantCreate(BaseModel):
    """Product variant creation schema."""
    variant_name: str = Field(..., min_length=1, max_length=100)
    price: Decimal = Field(..., gt=0, decimal_places=2)
    cost_price: Optional[Decimal] = Field(None, gt=0, decimal_places=2)
    quantity: int = Field(default=0, ge=0)
    barcode: Optional[str] = Field(None, max_length=50)
    hsn_code: Optional[str] = Field(None, max_length=20)
    gst_rate: Decimal = Field(default=Decimal("0.00"), ge=0, le=100, decimal_places=2)
    is_default: bool = False

class ProductVariantResponse(BaseModel):
    """Product variant response schema."""
    variant_id: int
    product_id: int
    variant_name: str
    price: Decimal
    cost_price: Optional[Decimal]
    quantity: int
    barcode: Optional[str]
    hsn_code: Optional[str]
    gst_rate: Decimal
    is_default: bool
    is_active: bool
    created_at: datetime
    
    model_config = {"from_attributes": True}

# ============================================================================
# PRODUCT SCHEMAS
# ============================================================================

class ProductCreate(BaseModel):
    """Product creation schema."""
    category_id: int
    subcategory_id: Optional[int] = None
    brand_id: Optional[int] = None
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    variants: List[ProductVariantCreate] = []

class ProductResponse(BaseModel):
    """Product response schema with variants and images."""
    product_id: int
    category_id: int
    subcategory_id: Optional[int]
    brand_id: Optional[int]
    name: str
    description: Optional[str]
    is_active: bool
    created_at: datetime
    variants: List[ProductVariantResponse] = []
    images: List[ProductImageResponse] = []
    
    model_config = {"from_attributes": True}  # ✅ This is required

