from typing import List, Optional
from pydantic import BaseModel, Field
from datetime import datetime
from decimal import Decimal


class OrderItemCreate(BaseModel):
    """Order item creation schema."""
    variant_id: int
    quantity: int = Field(..., gt=0)


class OrderItemResponse(BaseModel):
    """Order item response schema."""
    order_item_id: int
    order_id: int
    variant_id: int
    quantity: int
    unit_price: Decimal
    total_price: Decimal
    hsn_code: Optional[str]
    gst_rate: Decimal
    gst_amount: Decimal
    created_at: datetime
    
    model_config = {"from_attributes": True}


class OrderCreate(BaseModel):
    """Order creation schema."""
    items: List[OrderItemCreate]
    delivery_address_id: int
    billing_address_id: int


class OrderResponse(BaseModel):
    """Order response schema."""
    order_id: int
    order_number: str
    user_id: int
    order_status: str
    payment_status: str
    sub_total: Decimal
    discount_amount: Decimal
    delivery_charges: Decimal
    total_amount: Decimal
    delivery_address_id: Optional[int]
    billing_address_id: Optional[int]
    created_at: datetime
    order_items: List[OrderItemResponse] = []
    
    model_config = {"from_attributes": True}


class OrderStatusUpdate(BaseModel):
    """Order status update schema."""
    order_status: str = Field(
        ...,
        description="pending, confirmed, processing, shipped, delivered, cancelled"
    )
