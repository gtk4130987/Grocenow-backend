from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.cart import CartGroup, CartItem
from app.models.product import ProductVariant
from decimal import Decimal

from app.models.cart import CartItem
from app.models.product import ProductVariant



def create_cart_group(db: Session, user_id: int, group_name: str) -> CartGroup:
    cart_group = CartGroup(user_id=user_id, group_name=group_name)
    db.add(cart_group)
    db.commit()
    db.refresh(cart_group)
    return cart_group


def get_user_cart_groups(db: Session, user_id: int) -> List[CartGroup]:
    return db.query(CartGroup).filter(CartGroup.user_id == user_id).all()


def get_cart_group_by_id(db: Session, cart_group_id: int, user_id: int) -> Optional[CartGroup]:
    return db.query(CartGroup).filter(
        CartGroup.cart_group_id == cart_group_id,
        CartGroup.user_id == user_id
    ).first()


def update_cart_group(db: Session, cart_group_id: int, user_id: int, new_group_name: str) -> Optional[CartGroup]:
    cart_group = get_cart_group_by_id(db, cart_group_id, user_id)
    if cart_group:
        cart_group.group_name = new_group_name
        db.commit()
        db.refresh(cart_group)
        return cart_group
    return None


def delete_cart_group(db: Session, cart_group_id: int, user_id: int) -> bool:
    cart_group = get_cart_group_by_id(db, cart_group_id, user_id)
    if cart_group:
        db.query(CartItem).filter(CartItem.cart_group_id == cart_group_id).delete()
        db.delete(cart_group)
        db.commit()
        return True
    return False


def add_to_cart(db: Session, cart_group_id: int, variant_id: int, quantity: int) -> CartItem:
    variant = db.query(ProductVariant).filter(ProductVariant.variant_id == variant_id).first()
    if not variant:
        raise ValueError("Product variant not found")

    unit_price = variant.price
    sub_total = unit_price * quantity

    existing_item = db.query(CartItem).filter(
        CartItem.cart_group_id == cart_group_id,
        CartItem.variant_id == variant_id
    ).first()

    if existing_item:
        existing_item.quantity += quantity
        existing_item.sub_total = existing_item.unit_price * existing_item.quantity
        db.commit()
        db.refresh(existing_item)
        return existing_item

    cart_item = CartItem(
        cart_group_id=cart_group_id,
        variant_id=variant_id,
        quantity=quantity,
        unit_price=unit_price,
        sub_total=sub_total
    )
    db.add(cart_item)
    db.commit()
    db.refresh(cart_item)
    return cart_item


def update_cart_item_quantity(db: Session, cart_item_id: int, quantity: int) -> Optional[CartItem]:
    cart_item = db.query(CartItem).filter(CartItem.cart_item_id == cart_item_id).first()
    if cart_item:
        cart_item.quantity = quantity
        cart_item.sub_total = cart_item.unit_price * quantity
        db.commit()
        db.refresh(cart_item)
    return cart_item


def get_cart_items(db: Session, cart_group_id: int) -> List[CartItem]:
    return db.query(CartItem).filter(CartItem.cart_group_id == cart_group_id).all()


def get_cart_item_by_id(db: Session, cart_item_id: int) -> Optional[CartItem]:
    return db.query(CartItem).filter(CartItem.cart_item_id == cart_item_id).first()


def delete_cart_item(db: Session, cart_item_id: int) -> bool:
    cart_item = get_cart_item_by_id(db, cart_item_id)
    if cart_item:
        db.delete(cart_item)
        db.commit()
        return True
    return False


def clear_cart_group(db: Session, cart_group_id: int) -> bool:
    db.query(CartItem).filter(CartItem.cart_group_id == cart_group_id).delete()
    db.commit()
    return True


def get_total_products_in_cart(db: Session, cart_group_id: int) -> int:
    total_quantity = db.query(func.sum(CartItem.quantity)).filter(
        CartItem.cart_group_id == cart_group_id
    ).scalar() or 0
    return total_quantity


def get_total_revenue_in_cart(db: Session, cart_group_id: int) -> Decimal:
    total_revenue = db.query(func.sum(CartItem.sub_total)).filter(
        CartItem.cart_group_id == cart_group_id
    ).scalar() or Decimal('0.0')
    return total_revenue


def filter_duplicate_cart_groups(db: Session, user_id: int) -> List[CartGroup]:
    groups = get_user_cart_groups(db, user_id)
    seen = set()
    duplicates = []
    for group in groups:
        key = (group.group_name.lower(), user_id)
        if key in seen:
            duplicates.append(group)
        else:
            seen.add(key)
    return duplicates


def check_cart_stock_status(db: Session, cart_group_id: int) -> Dict[str, Any]:
    """
    Check stock status for all items in a cart group.
    Returns low stock alerts for items with stock <= 10.
    """
    
    # Get all cart items for the group
    cart_items = db.query(CartItem).filter(
        CartItem.cart_group_id == cart_group_id
    ).all()
    
    if not cart_items:
        return {
            "cart_group_id": cart_group_id,
            "total_items": 0,
            "message": "Cart group is empty",
            "low_stock_alerts": [],
            "has_low_stock": False
        }
    
    low_stock_alerts = []
    threshold = 10
    
    for item in cart_items:
        # Get variant with current stock
        variant = db.query(ProductVariant).filter(
            ProductVariant.variant_id == item.variant_id
        ).first()
        
        if variant and variant.quantity <= threshold:
            low_stock_alerts.append({
                "cart_item_id": item.cart_item_id,
                "variant_id": item.variant_id,
                "product_name": variant.product.product_name if variant.product else "Unknown",
                "variant_name": variant.variant_name,
                "sku": variant.sku,
                "requested_quantity": item.quantity,
                "available_stock": variant.quantity,
                "threshold": threshold,
                "alert": f"Low stock! Only {variant.quantity} left"
            })
    
    return {
        "cart_group_id": cart_group_id,
        "total_items": len(cart_items),
        "low_stock_alerts": low_stock_alerts,
        "has_low_stock": len(low_stock_alerts) > 0,
        "threshold": threshold
    }   