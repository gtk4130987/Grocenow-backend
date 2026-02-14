from typing import List, Optional
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models.order import Order, OrderItem, Payment
from app.models.cart import CartGroup, CartItem
from app.models.product import ProductVariant
from datetime import datetime
from decimal import Decimal

def create_order_and_payment_from_cart(
    db: Session,
    cart_group_id: int,
    user_id: int,
    payment_method: str,
    gateway: str | None = None,
    delivery_address_id: int | None = None,
    billing_address_id: int | None = None
) -> dict:

    try:
        # One atomic transaction for: check stock -> create order -> create payment -> decrement stock -> clear cart
        with db.begin():

            # Verify cart belongs to user 
            cart = (
                db.query(CartGroup)
                .filter(CartGroup.cart_group_id == cart_group_id,
                        CartGroup.user_id == user_id)
                .first()
            )
            if not cart:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cart not found")

            cart_items = (
                db.query(CartItem)
                .filter(CartItem.cart_group_id == cart_group_id)
                .all()
            )
            if not cart_items:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cart is empty")

            # LOCK ALL variants first to reduce deadlock
            variant_ids = sorted({ci.variant_id for ci in cart_items})

            variants = (
                db.query(ProductVariant)
                .filter(ProductVariant.variant_id.in_(variant_ids))
                .with_for_update()  # row level lock happen
                .all()
            )
            variant_map = {v.variant_id: v for v in variants}

            # Validate stock while rows are locked
            for ci in cart_items:
                v = variant_map.get(ci.variant_id)
                if not v:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=f"Variant not found: {ci.variant_id}"
                    )
                if v.quantity < ci.quantity:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=f"Insufficient stock for variant {ci.variant_id}"
                    )

            # Calculate totals
            subtotal = sum(item.sub_total for item in cart_items)
            discount_amount = Decimal("0.00")
            delivery_charges = Decimal("50.00") if subtotal < 500 else Decimal("0.00")
            total_amount = subtotal - discount_amount + delivery_charges

            order_number = f"ORD{datetime.now().strftime('%Y%m%d%H%M%S')}{user_id}"

            order = Order(
                user_id=user_id,
                order_number=order_number,
                order_status="pending",
                payment_status="pending",
                sub_total=subtotal,
                discount_amount=discount_amount,
                delivery_charges=delivery_charges,
                total_amount=total_amount,
                delivery_address_id=delivery_address_id,
                billing_address_id=billing_address_id
            )
            db.add(order)
            db.flush()  # get order.order_id without committing

            # Create order items
            for ci in cart_items:
                v = variant_map[ci.variant_id]
                gst_rate = v.gst_rate or Decimal("0.00")
                unit_price = ci.unit_price
                quantity = ci.quantity
                total_price = unit_price * quantity
                gst_amount = (total_price * gst_rate) / 100

                db.add(OrderItem(
                    order_id=order.order_id,
                    variant_id=ci.variant_id,
                    quantity=quantity,
                    unit_price=unit_price,
                    total_price=total_price,
                    hsn_code=v.hsn_code,
                    gst_rate=gst_rate,
                    gst_amount=gst_amount
                ))

            payment = Payment(
                order_id=order.order_id,
                payment_method=payment_method,
                amount=total_amount,
                gateway=gateway,
                payment_status="pending"
            )
            db.add(payment)
            db.flush()

            # Stock update must happen while the variant rows are still locked
            if payment_method == "cod":
                payment.payment_status = "success"
                payment.processed_at = datetime.now()
                order.payment_status = "paid"
                order.order_status = "confirmed"

                for ci in cart_items:
                    v = variant_map[ci.variant_id]
                    v.quantity -= ci.quantity  # safe because row is locked 

                db.query(CartItem).filter(CartItem.cart_group_id == cart_group_id).delete()

        # outside transaction: refresh for response
        db.refresh(order)
        db.refresh(payment)

        return {
            "order": order,
            "payment": payment,
            "message": "Order placed successfully" if payment_method == "cod" else "Payment pending"
        }

    except:
        db.rollback()
        raise



def confirm_payment(
    db: Session,
    payment_id: int,
    cart_group_id: int,
    transaction_id: Optional[str] = None
) -> Payment:
    """Confirm payment and reduce stock, clear cart."""
    payment = db.query(Payment).filter(Payment.payment_id == payment_id).first()
    
    if not payment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Payment not found"
        )
    
    if payment.payment_status == "success":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Payment already confirmed"
        )
    
    # Update payment status
    payment.payment_status = "success"
    payment.gateway_transaction_id = transaction_id
    payment.processed_at = datetime.now()
    
    # Update order payment status
    order = db.query(Order).filter(Order.order_id == payment.order_id).first()
    if order:
        order.payment_status = "paid"
        order.order_status = "confirmed"
    
    # Get cart items to reduce stock
    cart_items = db.query(CartItem).filter(
        CartItem.cart_group_id == cart_group_id
    ).all()
    
    # Reduce stock
    for cart_item in cart_items:
        variant = db.query(ProductVariant).filter(
            ProductVariant.variant_id == cart_item.variant_id
        ).first()
        if variant:
            variant.quantity -= cart_item.quantity
    
    # Clear cart items
    db.query(CartItem).filter(CartItem.cart_group_id == cart_group_id).delete()
    
    db.commit()
    db.refresh(payment)
    
    return payment
