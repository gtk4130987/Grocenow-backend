from typing import Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Form
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.api.deps import get_current_active_user
from app.schemas.wishlist import WishlistGroupResponse, WishlistItemResponse
from app.models.user import User
from app.models.wishlist import WishlistGroup, WishlistItem
import app.crud.wishlist as crud_wishlist


router = APIRouter()


@router.post("/wishlist-groups", response_model=WishlistGroupResponse, status_code=status.HTTP_201_CREATED)
def create_wishlist_group(
    group_name: str = Form(..., description="Wishlist group name"),
    is_default: bool = Form(False, description="Set as default wishlist"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Create a new wishlist group - Form input."""
    if is_default:
        # Unset other default groups
        db.query(WishlistGroup).filter(
            WishlistGroup.user_id == current_user.user_id,
            WishlistGroup.is_default == True
        ).update({"is_default": False})
        db.commit()

    if crud_wishlist.check_duplicate_wishlist_group(db, current_user.user_id, group_name):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Duplicate group name"
        )

    return crud_wishlist.create_wishlist_group(db, current_user.user_id, group_name, is_default)


@router.get("/wishlist-groups", response_model=List[WishlistGroupResponse])
def list_wishlist_groups(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """List all wishlist groups for current user."""
    return crud_wishlist.list_wishlist_groups(db, current_user.user_id)


@router.put("/wishlist-groups/{wishlist_group_id}", response_model=WishlistGroupResponse)
def update_wishlist_group(
    wishlist_group_id: int,
    group_name: Optional[str] = Form(None, description="New group name"),
    is_default: Optional[bool] = Form(None, description="Set as default wishlist"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Update wishlist group - Form input."""
    updated_group = crud_wishlist.update_wishlist_group(
        db, wishlist_group_id, group_name, is_default
    )
    if not updated_group:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Wishlist group not found"
        )
    return updated_group


@router.delete("/wishlist-groups/{wishlist_group_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_wishlist_group(
    wishlist_group_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> None:
    """Delete wishlist group."""
    success = crud_wishlist.delete_wishlist_group(db, wishlist_group_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Wishlist group not found"
        )



@router.post("/wishlist-groups/{wishlist_group_id}/items", response_model=WishlistItemResponse, status_code=status.HTTP_201_CREATED)
def add_to_wishlist(
    wishlist_group_id: int,
    variant_id: int = Form(..., description="Product variant ID"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Add item to wishlist - Form input."""
    existing_item = db.query(WishlistItem).filter(
        WishlistItem.wishlist_group_id == wishlist_group_id,
        WishlistItem.variant_id == variant_id
    ).first()
    
    if existing_item:
        return existing_item
    
    return crud_wishlist.add_to_wishlist(db, wishlist_group_id, variant_id)


@router.get("/wishlist-groups/{wishlist_group_id}/items", response_model=List[WishlistItemResponse])
def get_wishlist_items(
    wishlist_group_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Get all items in wishlist group."""
    items = crud_wishlist.list_wishlist_items(db, wishlist_group_id)
    if not items:
        return []
    return items


@router.delete("/wishlist-items/{wishlist_item_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_from_wishlist(
    wishlist_item_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> None:
    """Remove item from wishlist."""
    wishlist_item = db.query(WishlistItem).filter(
        WishlistItem.wishlist_item_id == wishlist_item_id
    ).first()
    
    if not wishlist_item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Wishlist item not found"
        )
    
    db.delete(wishlist_item)
    db.commit()


@router.delete("/wishlist-groups/{wishlist_group_id}/clear", status_code=status.HTTP_204_NO_CONTENT)
def clear_wishlist_group(
    wishlist_group_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> None:
    """Clear all items from wishlist group."""
    db.query(WishlistItem).filter(
        WishlistItem.wishlist_group_id == wishlist_group_id
    ).delete()
    db.commit()


@router.post("/wishlist-groups/{wishlist_group_id}/duplicate", response_model=WishlistGroupResponse, status_code=status.HTTP_201_CREATED)
def duplicate_wishlist_group(
    wishlist_group_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Duplicate a wishlist group with all its items (keeps same name)."""
    
    # Get original wishlist group
    original_wishlist = db.query(WishlistGroup).filter(
        WishlistGroup.wishlist_group_id == wishlist_group_id,
        WishlistGroup.user_id == current_user.user_id
    ).first()
    
    if not original_wishlist:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Wishlist group not found or doesn't belong to you"
        )
    
    # Create new wishlist group with same name
    new_wishlist = WishlistGroup(
        user_id=current_user.user_id,
        group_name=original_wishlist.group_name,
        is_default=False  # Don't copy default status
    )
    db.add(new_wishlist)
    db.commit()
    db.refresh(new_wishlist)
    
    # Get all items from original wishlist
    original_items = db.query(WishlistItem).filter(
        WishlistItem.wishlist_group_id == wishlist_group_id
    ).all()
    
    # Duplicate all wishlist items
    for item in original_items:
        new_item = WishlistItem(
            wishlist_group_id=new_wishlist.wishlist_group_id,
            variant_id=item.variant_id
        )
        db.add(new_item)
    
    db.commit()
    db.refresh(new_wishlist)
    
    return new_wishlist
