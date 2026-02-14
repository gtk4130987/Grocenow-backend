from typing import Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Form, Response
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.api.deps import get_current_active_user
from app.schemas.order import OrderResponse
from app.models.user import User
from app.crud import order as order_crud

router = APIRouter()


@router.get("/orders", response_model=List[OrderResponse])
def list_my_orders(
    skip: int = 0,
    limit: int = 100,
    order_status: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """List all my orders with optional status filter."""
    orders = order_crud.get_user_orders(
        db=db,
        user_id=current_user.user_id,
        skip=skip,
        limit=limit,
        status_filter=order_status
    )
    return orders


@router.get("/orders/{order_id}", response_model=OrderResponse)
def get_my_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Get specific order by ID."""
    order = order_crud.get_order_by_id(db, order_id)
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    if order.user_id != current_user.user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    return order



@router.post("/orders/{order_id}/cancel", response_model=OrderResponse)
def cancel_my_order(
    order_id: int,
    cancellation_reason: Optional[str] = Form(None, description="Reason for cancellation"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Cancel my order - Form input."""
    order = order_crud.get_order_by_id(db, order_id)
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    if order.user_id != current_user.user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    if order.order_status not in ["pending", "confirmed"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot cancel order with status: {order.order_status}"
        )
    
    cancelled_order = order_crud.cancel_order(db, order_id, cancellation_reason)
    return cancelled_order



@router.get("/orders/{order_id}/track")
def track_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Track order status and history."""
    order = order_crud.get_order_by_id(db, order_id)
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    if order.user_id != current_user.user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    tracking_info = order_crud.get_order_tracking(db, order_id)
    return tracking_info



@router.post("/orders/{order_id}/reorder")
def reorder(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Add all items from previous order to cart."""
    order = order_crud.get_order_by_id(db, order_id)
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    if order.user_id != current_user.user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    result = order_crud.reorder_items(db, order_id, current_user.user_id)
    return result



@router.get("/orders/{order_id}/invoice/download")
def download_invoice(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Download order invoice as PDF."""
    order = order_crud.get_order_by_id(db, order_id)
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    if order.user_id != current_user.user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    if order.payment_status != "paid":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invoice not available. Payment not completed."
        )
    
    # Generate invoice PDF
    pdf_content = order_crud.generate_invoice_pdf(db, order_id)
    
    if not pdf_content:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Failed to generate invoice"
        )
    
    # Return PDF using Response (simpler, no streaming issues)
    return Response(
        content=pdf_content,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f"attachment; filename=invoice_{order.order_number}.pdf"
        }
    )


@router.get("/orders/{order_id}/invoice/view")
def view_invoice(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """View invoice details (JSON format)."""
    order = order_crud.get_order_by_id(db, order_id)
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    if order.user_id != current_user.user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    if order.payment_status != "paid":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invoice not available. Payment not completed."
        )
    
    invoice = order_crud.get_invoice_details(db, order_id)
    return invoice



@router.get("/orders/statistics/summary")
def my_order_statistics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Get my order statistics."""
    stats = order_crud.get_user_order_statistics(db, current_user.user_id)
    return stats


@router.get("/orders/recent/list")
def recent_orders(
    limit: int = 5,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Get recent orders."""
    orders = order_crud.get_user_orders(
        db=db,
        user_id=current_user.user_id,
        skip=0,
        limit=limit
    )
    return orders
