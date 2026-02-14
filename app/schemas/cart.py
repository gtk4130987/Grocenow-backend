from typing import List
from pydantic import BaseModel, Field
from datetime import datetime
from decimal import Decimal


class CartItemCreate(BaseModel):
    """Cart item creation schema."""
    variant_id: int
    quantity: int = Field(..., gt=0)


class CartItemUpdate(BaseModel):
    """Cart item update schema."""
    quantity: int = Field(..., gt=0)


class CartItemResponse(BaseModel):
    """Cart item response schema."""
    cart_item_id: int
    cart_group_id: int
    variant_id: int
    quantity: int
    unit_price: Decimal
    sub_total: Decimal
    created_at: datetime
    
    model_config = {"from_attributes": True}


class CartGroupCreate(BaseModel):
    """Cart group creation schema."""
    group_name: str = Field(..., min_length=1, max_length=100)


class CartGroupResponse(BaseModel):
    """Cart group response schema."""
    cart_group_id: int
    user_id: int
    group_name: str
    created_at: datetime
    cart_items: List[CartItemResponse] = []
    
    model_config = {"from_attributes": True}    

class CartGroupUpdate(BaseModel):
    group_name: str

