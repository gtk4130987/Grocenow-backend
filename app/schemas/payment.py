from pydantic import BaseModel, condecimal
from typing import Optional
from decimal import Decimal
from enum import Enum

class PaymentMethod(str, Enum):
    cod = "cod"
    netbanking = "netbanking"
    upi = "upi"
    card = "card"

class PaymentCreate(BaseModel):
    order_id: int
    payment_method: PaymentMethod
    amount: condecimal(max_digits=12, decimal_places=2)
    gateway: Optional[str] = None

class PaymentResponse(BaseModel):
    payment_id: int
    order_id: int
    payment_method: PaymentMethod  # Enum for clear OpenAPI
    gateway: Optional[str]
    amount: Decimal
    payment_status: str
    gateway_transaction_id: Optional[str]
    failure_reason: Optional[str]
    processed_at: Optional[str]

    class Config:
        orm_mode = True

class PaymentUpdate(BaseModel):
    payment_status: str
    gateway_transaction_id: Optional[str] = None
    failure_reason: Optional[str] = None

class RefundRequest(BaseModel):
    reason: str
