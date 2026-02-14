from typing import List,Optional
from pydantic import BaseModel, Field
from datetime import datetime


class WishlistItemCreate(BaseModel):
    """Wishlist item creation schema."""
    variant_id: int


class WishlistItemResponse(BaseModel):
    """Wishlist item response schema."""
    wishlist_item_id: int
    wishlist_group_id: int
    variant_id: int
    created_at: datetime
    
    model_config = {"from_attributes": True}


class WishlistGroupCreate(BaseModel):
    """Wishlist group creation schema."""
    group_name: str = Field(..., min_length=1, max_length=100)
    is_default: bool = False


class WishlistGroupResponse(BaseModel):
    """Wishlist group response schema."""
    wishlist_group_id: int
    user_id: int
    group_name: str
    is_default: bool
    created_at: datetime
    wishlist_items: List[WishlistItemResponse] = []
    
    model_config = {"from_attributes": True}

class WishlistGroupUpdate(BaseModel):
    group_name: Optional[str] = None
    is_default: Optional[bool] = None

    class Config:
        from_attributes = True