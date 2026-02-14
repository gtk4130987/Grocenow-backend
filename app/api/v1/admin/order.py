from typing import Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Form
from sqlalchemy.orm import Session
from datetime import datetime
from app.core.database import get_db
from app.api.deps import get_current_admin
from app.schemas.order import OrderResponse
from app.models.user import User
from app.crud import order as order_crud

router = APIRouter()



@router.get("/orders", response_model=List[OrderResponse])
def list_all_orders(
    skip: int = 0,
    limit: int = 100,
    order_status: Optional[str] = None,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
) -> Any:
    """List all orders with optional status filter."""
    orders = order_crud.get_all_orders(db, skip, limit, order_status)
    return orders


@router.get("/orders/{order_id}", response_model=OrderResponse)
def get_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
) -> Any:
    """Get order by ID."""
    order = order_crud.get_order_by_id(db, order_id)
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Order not found"
        )
    return order



@router.put("/orders/{order_id}/status", response_model=OrderResponse)
def update_order_status(
    order_id: int,
    order_status: str = Form(..., description="New order status (pending, processing, shipped, delivered, cancelled)"),
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
) -> Any:
    """Update order status - Form input."""
    order = order_crud.update_order_status(db, order_id, order_status)
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Order not found"
        )
    return order



@router.post("/orders/bulk-update-status")
def bulk_update_status(
    order_ids: str = Form(..., description="Comma-separated order IDs (e.g., 1,2,3)"),
    order_status: str = Form(..., description="New status for all orders"),
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
) -> Any:
    """Bulk update order statuses - Form input."""
    # Parse comma-separated IDs
    try:
        ids_list = [int(id.strip()) for id in order_ids.split(",")]
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid order IDs format. Use comma-separated numbers."
        )
    
    updated_count = order_crud.bulk_update_order_status(db, ids_list, order_status)
    
    return {
        "message": f"Successfully updated {updated_count} orders",
        "updated_count": updated_count,
        "new_status": order_status
    }



@router.post("/orders/{order_id}/cancel", response_model=OrderResponse)
def cancel_order(
    order_id: int,
    cancellation_reason: Optional[str] = Form(None, description="Reason for cancellation"),
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
) -> Any:
    """Cancel an order and restore stock - Form input."""
    order = order_crud.cancel_order(db, order_id, cancellation_reason)
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    return order



@router.get("/orders/statistics/dashboard")
def get_order_stats(
    days: int = 30,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
) -> Any:
    """Get order statistics for admin dashboard."""
    stats = order_crud.get_order_statistics(db, days)
    return stats



@router.get("/orders/search/advanced", response_model=List[OrderResponse])
def search_orders(
    order_number: Optional[str] = None,
    user_id: Optional[int] = None,
    status: Optional[str] = None,
    from_date: Optional[str] = None,
    to_date: Optional[str] = None,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
) -> Any:
    """Advanced order search with multiple filters."""
    # Parse dates if provided
    from_datetime = datetime.fromisoformat(from_date) if from_date else None
    to_datetime = datetime.fromisoformat(to_date) if to_date else None
    
    orders = order_crud.search_orders(
        db, order_number, user_id, status, from_datetime, to_datetime
    )
    return orders
