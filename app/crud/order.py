from typing import List, Optional
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models.order import Order, OrderItem, Invoice
from app.models.product import ProductVariant
from datetime import datetime, timedelta
from app.models.cart import CartGroup, CartItem
from sqlalchemy import func
from decimal import Decimal
import io
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas


def get_order_by_id(db: Session, order_id: int) -> Optional[Order]:
    """Get order by ID."""
    return db.query(Order).filter(Order.order_id == order_id).first()


def get_all_orders(
    db: Session, 
    skip: int = 0, 
    limit: int = 100, 
    order_status: Optional[str] = None
) -> List[Order]:
    """Get all orders with optional status filter."""
    query = db.query(Order)
    if order_status:
        query = query.filter(Order.order_status == order_status)
    return query.order_by(Order.created_at.desc()).offset(skip).limit(limit).all()


def get_orders_by_user(db: Session, user_id: int) -> List[Order]:
    """Get all orders for a specific user."""
    return db.query(Order).filter(Order.user_id == user_id).order_by(Order.created_at.desc()).all()



def update_order_status(db: Session, order_id: int, new_status: str) -> Optional[Order]:
    """Update order status."""
    order = get_order_by_id(db, order_id)
    if not order:
        return None
    
    order.order_status = new_status
    order.updated_at = datetime.now()
    
    db.commit()
    db.refresh(order)
    return order


def bulk_update_order_status(db: Session, order_ids: List[int], new_status: str) -> int:
    """Bulk update order statuses."""
    updated_count = db.query(Order).filter(
        Order.order_id.in_(order_ids)
    ).update(
        {"order_status": new_status, "updated_at": datetime.now()},
        synchronize_session=False
    )
    db.commit()
    return updated_count



def cancel_order(db: Session, order_id: int, cancellation_reason: Optional[str] = None) -> Optional[Order]:
    """Cancel an order and restore product stock."""
    order = get_order_by_id(db, order_id)
    if not order:
        return None
    
    # Only allow cancellation if order is pending or processing
    if order.order_status not in ["pending", "processing"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot cancel order with status: {order.order_status}"
        )
    
    # Restore stock for all items
    order_items = db.query(OrderItem).filter(OrderItem.order_id == order_id).all()
    for item in order_items:
        variant = db.query(ProductVariant).filter(
            ProductVariant.variant_id == item.variant_id
        ).first()
        if variant:
            variant.quantity += item.quantity
    
    # Update order status
    order.order_status = "cancelled"
    order.updated_at = datetime.now()
    
    db.commit()
    db.refresh(order)
    return order



def get_order_statistics(db: Session, days: int = 30) -> dict:
    """Get order statistics for dashboard."""
    start_date = datetime.now() - timedelta(days=days)
    
    # Total orders
    total_orders = db.query(Order).filter(Order.created_at >= start_date).count()
    
    # Orders by status
    orders_by_status = db.query(
        Order.order_status,
        func.count(Order.order_id).label('count')
    ).filter(Order.created_at >= start_date).group_by(Order.order_status).all()
    
    # Total revenue
    total_revenue = db.query(func.sum(Order.total_amount)).filter(
        Order.created_at >= start_date,
        Order.order_status.in_(["delivered", "completed"])
    ).scalar() or 0
    
    # Average order value
    avg_order_value = db.query(func.avg(Order.total_amount)).filter(
        Order.created_at >= start_date
    ).scalar() or 0
    
    return {
        "total_orders": total_orders,
        "orders_by_status": {status: count for status, count in orders_by_status},
        "total_revenue": float(total_revenue),
        "average_order_value": float(avg_order_value),
        "period_days": days
    }


def get_pending_orders_count(db: Session) -> int:
    """Get count of pending orders."""
    return db.query(Order).filter(Order.order_status == "pending").count()


def search_orders(
    db: Session,
    order_number: Optional[str] = None,
    user_id: Optional[int] = None,
    status: Optional[str] = None,
    from_date: Optional[datetime] = None,
    to_date: Optional[datetime] = None
) -> List[Order]:
    """Search orders with multiple filters."""
    query = db.query(Order)
    
    if order_number:
        query = query.filter(Order.order_number.ilike(f"%{order_number}%"))
    if user_id:
        query = query.filter(Order.user_id == user_id)
    if status:
        query = query.filter(Order.order_status == status)
    if from_date:
        query = query.filter(Order.created_at >= from_date)
    if to_date:
        query = query.filter(Order.created_at <= to_date)
    
    return query.order_by(Order.created_at.desc()).all()



def get_order_by_id(db: Session, order_id: int) -> Optional[Order]:
    """Get order by ID."""
    return db.query(Order).filter(Order.order_id == order_id).first()


def get_user_orders(
    db: Session,
    user_id: int,
    skip: int = 0,
    limit: int = 100,
    status_filter: Optional[str] = None
) -> List[Order]:
    """Get all orders for a user with optional status filter."""
    query = db.query(Order).filter(Order.user_id == user_id)
    
    if status_filter:
        query = query.filter(Order.order_status == status_filter)
    
    return query.order_by(Order.created_at.desc()).offset(skip).limit(limit).all()


def cancel_order(db: Session, order_id: int, reason: Optional[str] = None) -> Order:
    """Cancel order and restore stock."""
    order = get_order_by_id(db, order_id)
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    # Restore stock
    order_items = db.query(OrderItem).filter(OrderItem.order_id == order_id).all()
    for item in order_items:
        variant = db.query(ProductVariant).filter(
            ProductVariant.variant_id == item.variant_id
        ).first()
        if variant:
            variant.quantity += item.quantity
    
    # Update order status
    order.order_status = "cancelled"
    order.updated_at = datetime.now()
    
    db.commit()
    db.refresh(order)
    return order

def get_order_tracking(db: Session, order_id: int) -> dict:
    """Get order tracking information."""
    order = get_order_by_id(db, order_id)
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    return {
        "order_number": order.order_number,
        "order_status": order.order_status,
        "payment_status": order.payment_status,
        "order_date": order.created_at,
        "last_updated": order.updated_at,
        "total_amount": float(order.total_amount)
    }


def reorder_items(db: Session, order_id: int, user_id: int) -> dict:
    """Add all items from order to cart."""
    from app.crud import cart as cart_crud
    
    order = get_order_by_id(db, order_id)
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    # Get or create default cart
    cart = db.query(CartGroup).filter(
        CartGroup.user_id == user_id
    ).first()
    
    if not cart:
        cart = CartGroup(user_id=user_id, group_name="My Cart")
        db.add(cart)
        db.commit()
        db.refresh(cart)
    
    # Add order items to cart
    order_items = db.query(OrderItem).filter(OrderItem.order_id == order_id).all()
    added_items = 0
    
    for item in order_items:
        variant = db.query(ProductVariant).filter(
            ProductVariant.variant_id == item.variant_id
        ).first()
        
        if variant and variant.quantity >= item.quantity:
            cart_crud.add_to_cart(db, cart.cart_group_id, item.variant_id, item.quantity)
            added_items += 1
    
    return {
        "message": f"Added {added_items} items to cart",
        "cart_group_id": cart.cart_group_id,
        "items_added": added_items
    }



def generate_invoice_pdf(db: Session, order_id: int) -> bytes:
    """Generate invoice PDF for order."""
    order = get_order_by_id(db, order_id)
    if not order:
        return None
    
    # Get or create invoice
    invoice = db.query(Invoice).filter(Invoice.order_id == order_id).first()
    if not invoice:
        invoice = create_invoice_for_order(db, order_id)
    
    # Create PDF buffer
    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter
    
    # Header
    p.setFont("Helvetica-Bold", 20)
    p.drawString(50, height - 50, "TAX INVOICE")
    
    p.setFont("Helvetica", 10)
    p.drawString(50, height - 80, "GroceNow Grocery")
    p.drawString(50, height - 95, "123 Main Street, City, State")
    p.drawString(50, height - 110, "GSTIN: 29XXXXX1234X1ZX")
    
    # Invoice details
    p.drawString(400, height - 80, f"Invoice No: {invoice.invoice_number}")
    p.drawString(400, height - 95, f"Order No: {order.order_number}")
    p.drawString(400, height - 110, f"Date: {invoice.invoice_date.strftime('%d-%m-%Y')}")
    
    # Line separator
    p.line(50, height - 130, width - 50, height - 130)
    
    # Customer details
    y_position = height - 160
    p.setFont("Helvetica-Bold", 12)
    p.drawString(50, y_position, "Bill To:")
    p.setFont("Helvetica", 10)
    p.drawString(50, y_position - 15, f"Customer ID: {order.user_id}")
    
    # Order items table header
    y_position = height - 220
    p.setFont("Helvetica-Bold", 10)
    p.drawString(50, y_position, "Item")
    p.drawString(250, y_position, "Qty")
    p.drawString(300, y_position, "Price")
    p.drawString(370, y_position, "GST")
    p.drawString(450, y_position, "Total")
    
    p.line(50, y_position - 5, width - 50, y_position - 5)
    
    # Order items
    y_position -= 25
    p.setFont("Helvetica", 9)
    order_items = db.query(OrderItem).filter(OrderItem.order_id == order_id).all()
    
    for item in order_items:
        if y_position < 100:  # Start new page if needed
            p.showPage()
            y_position = height - 50
        
        p.drawString(50, y_position, f"Product #{item.variant_id}")
        p.drawString(250, y_position, str(item.quantity))
        p.drawString(300, y_position, f"₹{float(item.unit_price):.2f}")
        p.drawString(370, y_position, f"₹{float(item.gst_amount):.2f}")
        p.drawString(450, y_position, f"₹{float(item.total_price):.2f}")
        y_position -= 15
    
    # Line separator
    y_position -= 10
    p.line(50, y_position, width - 50, y_position)
    
    # Totals
    y_position -= 25
    p.setFont("Helvetica", 10)
    p.drawString(350, y_position, "Subtotal:")
    p.drawString(450, y_position, f"₹{float(order.sub_total):.2f}")
    
    y_position -= 15
    p.drawString(350, y_position, "Total GST:")
    p.drawString(450, y_position, f"₹{float(invoice.total_tax):.2f}")
    
    y_position -= 15
    p.drawString(350, y_position, "Delivery:")
    p.drawString(450, y_position, f"₹{float(order.delivery_charges):.2f}")
    
    y_position -= 15
    if order.discount_amount and order.discount_amount > 0:
        p.drawString(350, y_position, "Discount:")
        p.drawString(450, y_position, f"-₹{float(order.discount_amount):.2f}")
        y_position -= 15
    
    # Final total
    p.setFont("Helvetica-Bold", 12)
    p.line(350, y_position, width - 50, y_position)
    y_position -= 20
    p.drawString(350, y_position, "Grand Total:")
    p.drawString(450, y_position, f"₹{float(order.total_amount):.2f}")
    
    # Footer
    p.setFont("Helvetica", 8)
    p.drawString(50, 50, "Thank you for your business!")
    
    # Finalize PDF
    p.showPage()
    p.save()
    
    # Get PDF content
    buffer.seek(0)
    return buffer.read()


def get_invoice_details(db: Session, order_id: int) -> dict:
    """Get invoice details in JSON format."""
    order = get_order_by_id(db, order_id)
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    # Get or create invoice
    invoice = db.query(Invoice).filter(Invoice.order_id == order_id).first()
    if not invoice:
        invoice = create_invoice_for_order(db, order_id)
    
    return {
        "invoice_number": invoice.invoice_number,
        "order_number": order.order_number,
        "invoice_date": invoice.invoice_date.isoformat() if invoice.invoice_date else None,
        "sub_total": float(invoice.sub_total),
        "total_tax": float(invoice.total_tax),
        "delivery_charges": float(order.delivery_charges),
        "discount_amount": float(order.discount_amount) if order.discount_amount else 0,
        "total_amount": float(invoice.total_amount),
        "invoice_status": invoice.invoice_status,
        "payment_status": order.payment_status
    }

def create_invoice_for_order(db: Session, order_id: int) -> Invoice:
    """Create invoice for paid order."""
    order = get_order_by_id(db, order_id)
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    # Check if invoice already exists
    existing_invoice = db.query(Invoice).filter(Invoice.order_id == order_id).first()
    if existing_invoice:
        return existing_invoice
    
    # Calculate total tax
    order_items = db.query(OrderItem).filter(OrderItem.order_id == order_id).all()
    total_tax = sum(item.gst_amount for item in order_items)
    
    # Generate invoice number
    invoice_number = f"INV{datetime.now().strftime('%Y%m%d%H%M%S')}{order_id}"
    
    # Create invoice
    invoice = Invoice(
        order_id=order_id,
        invoice_number=invoice_number,
        invoice_date=datetime.now(),
        sub_total=order.sub_total,
        total_tax=total_tax,
        total_amount=order.total_amount,
        invoice_status="generated"
    )
    
    db.add(invoice)
    db.commit()
    db.refresh(invoice)
    
    return invoice


def get_user_order_statistics(db: Session, user_id: int) -> dict:
    """Get order statistics for user."""
    total_orders = db.query(Order).filter(Order.user_id == user_id).count()
    
    completed_orders = db.query(Order).filter(
        Order.user_id == user_id,
        Order.order_status == "delivered"
    ).count()
    
    total_spent = db.query(func.sum(Order.total_amount)).filter(
        Order.user_id == user_id,
        Order.payment_status == "paid"
    ).scalar() or 0
    
    return {
        "total_orders": total_orders,
        "completed_orders": completed_orders,
        "cancelled_orders": db.query(Order).filter(
            Order.user_id == user_id,
            Order.order_status == "cancelled"
        ).count(),
        "total_spent": float(total_spent)
    }