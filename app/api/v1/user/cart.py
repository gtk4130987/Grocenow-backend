from typing import List, Any, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Form
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.api.deps import get_current_active_user
from app.schemas.cart import (
    CartGroupResponse,
    CartItemResponse
)
from app.models.user import User
from app.crud import cart as crud_cart
from app.models.product import ProductVariant

router = APIRouter()


@router.post("/cart-groups", response_model=CartGroupResponse, status_code=status.HTTP_201_CREATED)
def create_cart_group(
    group_name: str = Form(..., description="Cart group name"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Create a new cart group - Form input."""
    cart_group = crud_cart.create_cart_group(db, current_user.user_id, group_name)
    return cart_group


@router.get("/cart-groups", response_model=List[CartGroupResponse])
def list_cart_groups(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """List all cart groups for current user."""
    cart_groups = crud_cart.get_user_cart_groups(db, current_user.user_id)
    return cart_groups


@router.put("/cart-groups/{cart_group_id}", response_model=CartGroupResponse)
def update_cart_group(
    cart_group_id: int,
    group_name: str = Form(..., description="New cart group name"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Update cart group name - Form input."""
    updated = crud_cart.update_cart_group(db, cart_group_id, current_user.user_id, group_name)
    if not updated:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cart group not found")
    return updated


@router.delete("/cart-groups/{cart_group_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_cart_group(
    cart_group_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> None:
    """Delete cart group."""
    deleted = crud_cart.delete_cart_group(db, cart_group_id, current_user.user_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cart group not found")


@router.delete("/cart-groups/{cart_group_id}/clear", status_code=status.HTTP_204_NO_CONTENT)
def clear_cart_group(
    cart_group_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> None:
    """Clear all items from cart group."""
    crud_cart.clear_cart_group(db, cart_group_id)


@router.post("/cart-groups/{cart_group_id}/duplicate", response_model=CartGroupResponse, status_code=status.HTTP_201_CREATED)
def duplicate_cart_group(
    cart_group_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Duplicate a cart group with all its items (keeps same name and all properties)."""
    from app.models.cart import CartGroup, CartItem
    
    # Get original cart group
    original_cart = db.query(CartGroup).filter(
        CartGroup.cart_group_id == cart_group_id,
        CartGroup.user_id == current_user.user_id
    ).first()
    
    if not original_cart:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cart group not found or doesn't belong to you"
        )
    
    # Create new cart group with same name and properties
    new_cart = CartGroup(
        user_id=current_user.user_id,
        group_name=original_cart.group_name  # Same name as original
    )
    db.add(new_cart)
    db.commit()
    db.refresh(new_cart)
    
    # Get all items from original cart
    original_items = db.query(CartItem).filter(
        CartItem.cart_group_id == cart_group_id
    ).all()
    
    # Duplicate all cart items with same properties
    for item in original_items:
        # Get variant to fetch current price and verify stock
        variant = db.query(ProductVariant).filter(
            ProductVariant.variant_id == item.variant_id
        ).first()
        
        if variant and variant.quantity >= item.quantity:
            # Use same unit_price and calculate sub_total
            unit_price = item.unit_price  # Keep original price
            sub_total = unit_price * item.quantity
            
            new_item = CartItem(
                cart_group_id=new_cart.cart_group_id,
                variant_id=item.variant_id,
                quantity=item.quantity,
                unit_price=unit_price, 
                sub_total=sub_total
            )
            db.add(new_item)
    
    db.commit()
    db.refresh(new_cart)
    
    return new_cart




@router.post("/cart-groups/{cart_group_id}/items", response_model=CartItemResponse, status_code=status.HTTP_201_CREATED)
def add_cart_item(
    cart_group_id: int,
    variant_id: int = Form(..., description="Product variant ID"),
    quantity: int = Form(..., description="Quantity to add", ge=1),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Add item to cart - Form input."""
    try:
        # Validate variant exists
        variant = db.query(ProductVariant).filter(
            ProductVariant.variant_id == variant_id
        ).first()
        
        if not variant:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, 
                detail=f"Product variant with ID {variant_id} not found"
            )
        
        if variant.quantity < quantity:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, 
                detail=f"Insufficient stock. Available: {variant.quantity}, Requested: {quantity}"
            )

        cart_item = crud_cart.add_to_cart(db, cart_group_id, variant_id, quantity)
        return cart_item

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail=f"Error adding to cart: {str(e)}"
        )


@router.get("/cart-groups/{cart_group_id}/items", response_model=List[CartItemResponse])
def list_cart_items(
    cart_group_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """List all items in cart group."""
    items = crud_cart.get_cart_items(db, cart_group_id)
    return items


@router.put("/cart-items/{cart_item_id}", response_model=CartItemResponse)
def update_cart_item(
    cart_item_id: int,
    quantity: int = Form(..., description="New quantity", ge=1),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Update cart item quantity - Form input."""
    cart_item = crud_cart.get_cart_item_by_id(db, cart_item_id)
    if not cart_item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cart item not found")

    variant = db.query(ProductVariant).filter(
        ProductVariant.variant_id == cart_item.variant_id
    ).first()
    
    if variant and variant.quantity < quantity:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail=f"Insufficient stock. Available: {variant.quantity}"
        )

    updated = crud_cart.update_cart_item_quantity(db, cart_item_id, quantity)
    if not updated:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Failed to update cart item")
    return updated


@router.delete("/cart-items/{cart_item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_cart_item(
    cart_item_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> None:
    """Delete item from cart."""
    deleted = crud_cart.delete_cart_item(db, cart_item_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cart item not found")


@router.get("/cart-groups/{cart_group_id}/total-products")
def total_products_in_cart(
    cart_group_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Get total number of products in cart group."""
    total = crud_cart.get_total_products_in_cart(db, cart_group_id)
    return {"total_products": total}


@router.get("/cart-groups/{cart_group_id}/total-revenue")
def total_revenue_in_cart(
    cart_group_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Get total revenue (cart value) for cart group."""
    total = crud_cart.get_total_revenue_in_cart(db, cart_group_id)
    return {"total_revenue": total}

@router.get("/cart-groups/{cart_group_id}/stock-status")
def cart_stock_status(
    cart_group_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """
    Check stock status for cart group.
    Returns low stock alerts for items with available stock <= 10.
    """
    from app.crud.cart import check_cart_stock_status
    from app.models.cart import CartGroup
    cart_group = db.query(CartGroup).filter(
        CartGroup.cart_group_id == cart_group_id,
        CartGroup.user_id == current_user.user_id
    ).first()
    
    if not cart_group:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cart group not found or doesn't belong to you"
        )
    
    stock_status = check_cart_stock_status(db, cart_group_id)
    return stock_status


