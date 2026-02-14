from typing import Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Form
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.api.deps import get_current_active_user
from app.schemas.payment import PaymentResponse
from app.schemas.order import OrderResponse
from app.models.user import User
from app.models.order import Order
from app.crud import payment as payment_crud
from enum import Enum

router = APIRouter()


# Payment method enum for dropdown
class PaymentMethodEnum(str, Enum):
    cod = "cod"
    upi = "upi"
    card = "card"
    net_banking = "net_banking"



@router.post("/payments/create_from_cart")
def create_order_and_payment(
    cart_group_id: int = Form(..., description="Cart group ID to checkout"),
    payment_method: PaymentMethodEnum = Form(..., description="Payment method"),
    gateway: Optional[str] = Form(None, description="Payment gateway (razorpay, paytm, stripe)"),
    delivery_address_id: Optional[int] = Form(None, description="Delivery address ID"),
    billing_address_id: Optional[int] = Form(None, description="Billing address ID"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> dict:
    """
    Create order and initiate payment from cart with address selection.
    """
    result = payment_crud.create_order_and_payment_from_cart(
        db=db,
        cart_group_id=cart_group_id,
        user_id=current_user.user_id,
        payment_method=payment_method.value,
        gateway=gateway,
        delivery_address_id=delivery_address_id,
        billing_address_id=billing_address_id
    )

    return {
        "message": result["message"],
        "order_id": result["order"].order_id,
        "order_number": result["order"].order_number,
        "payment_id": result["payment"].payment_id,
        "payment_status": result["payment"].payment_status,
        "total_amount": float(result["payment"].amount),
        "payment_method": payment_method.value
    }




@router.post("/payments/{payment_id}/confirm", response_model=PaymentResponse)
def confirm_payment(
    payment_id: int,
    cart_group_id: int = Form(..., description="Cart group ID"),
    gateway_transaction_id: Optional[str] = Form(None, description="Transaction ID from gateway"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Confirm payment after gateway success - Form input."""
    
    payment = payment_crud.confirm_payment(
        db=db,
        payment_id=payment_id,
        cart_group_id=cart_group_id,
        transaction_id=gateway_transaction_id
    )
    
    return payment

