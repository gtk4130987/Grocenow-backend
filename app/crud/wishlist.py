from typing import List, Optional
from sqlalchemy.orm import Session
from app.models.wishlist import WishlistGroup, WishlistItem


def create_wishlist_group(db: Session, user_id: int, group_name: str, is_default: bool = False) -> WishlistGroup:
    wishlist_group = WishlistGroup(user_id=user_id, group_name=group_name, is_default=is_default)
    db.add(wishlist_group)
    db.commit()
    db.refresh(wishlist_group)
    return wishlist_group


def list_wishlist_groups(db: Session, user_id: int) -> List[WishlistGroup]:
    return db.query(WishlistGroup).filter(WishlistGroup.user_id == user_id).all()


def add_to_wishlist(db: Session, wishlist_group_id: int, variant_id: int) -> WishlistItem:
    wishlist_item = WishlistItem(wishlist_group_id=wishlist_group_id, variant_id=variant_id)
    db.add(wishlist_item)
    db.commit()
    db.refresh(wishlist_item)
    return wishlist_item


def remove_from_wishlist(db: Session, wishlist_item_id: int) -> bool:
    wishlist_item = db.query(WishlistItem).filter(WishlistItem.wishlist_item_id == wishlist_item_id).first()
    if wishlist_item:
        db.delete(wishlist_item)
        db.commit()
        return True
    return False


def check_duplicate_wishlist_group(db: Session, user_id: int, group_name: str) -> bool:
    exists = db.query(WishlistGroup).filter(WishlistGroup.user_id == user_id, WishlistGroup.group_name == group_name).first()
    return exists is not None


def update_wishlist_group(db: Session, wishlist_group_id: int, group_name: str, is_default: Optional[bool] = None) -> Optional[WishlistGroup]:
    group = db.query(WishlistGroup).filter(WishlistGroup.wishlist_group_id == wishlist_group_id).first()
    if not group:
        return None
    group.group_name = group_name
    if is_default is not None:
        group.is_default = is_default
    db.commit()
    db.refresh(group)
    return group


def delete_wishlist_group(db: Session, wishlist_group_id: int) -> bool:
    group = db.query(WishlistGroup).filter(WishlistGroup.wishlist_group_id == wishlist_group_id).first()
    if not group:
        return False
    db.query(WishlistItem).filter(WishlistItem.wishlist_group_id == wishlist_group_id).delete()
    db.delete(group)
    db.commit()
    return True

def list_wishlist_items(db: Session, wishlist_group_id: int) -> List[WishlistItem]:
    """List all items in a wishlist group."""
    return db.query(WishlistItem).filter(WishlistItem.wishlist_group_id == wishlist_group_id).all()
