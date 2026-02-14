from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException, status, Form
from sqlalchemy.orm import Session
from typing import Optional
from app.core.database import get_db
from app.api.deps import get_current_active_user
from app.models.user import User
from app.schemas.user import AddressCreate, AddressUpdate, AddressResponse
from app.crud import profile_address as crud

router = APIRouter()


@router.get("/addresses", response_model=List[AddressResponse])
async def get_my_addresses(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """Get all addresses for current user."""
    return crud.get_user_addresses(db, current_user.user_id)


@router.post("/addresses", response_model=AddressResponse, status_code=status.HTTP_201_CREATED)
async def create_my_address(
    address_type: str = Form(..., description="home, work, or other"),
    full_name: str = Form(..., description="Full name"),
    phone_number: str = Form(..., description="Phone number"),
    address_line1: str = Form(..., description="Address line 1"),
    address_line2: Optional[str] = Form(None, description="Address line 2"),
    city: str = Form(..., description="City"),
    state: str = Form(..., description="State"),
    postal_code: str = Form(..., description="Postal code"),
    country_code: str = Form("IN", description="Country code"),
    latitude: Optional[float] = Form(None, description="Latitude"),
    longitude: Optional[float] = Form(None, description="Longitude"),
    is_default: bool = Form(False, description="Set as default address"),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """Create new address for current user - Form fields."""
    return crud.create_address_for_user(
        db=db,
        user_id=current_user.user_id,
        address_type=address_type,
        full_name=full_name,
        phone_number=phone_number,
        address_line1=address_line1,
        address_line2=address_line2,
        city=city,
        state=state,
        postal_code=postal_code,
        country_code=country_code,
        latitude=latitude,
        longitude=longitude,
        is_default=is_default
    )


@router.put("/addresses/{address_id}", response_model=AddressResponse)
async def update_my_address(
    address_id: int,
    address_type: Optional[str] = Form(None, description="home, work, or other"),
    full_name: Optional[str] = Form(None, description="Full name"),
    phone_number: Optional[str] = Form(None, description="Phone number"),
    address_line1: Optional[str] = Form(None, description="Address line 1"),
    address_line2: Optional[str] = Form(None, description="Address line 2"),
    city: Optional[str] = Form(None, description="City"),
    state: Optional[str] = Form(None, description="State"),
    postal_code: Optional[str] = Form(None, description="Postal code"),
    latitude: Optional[float] = Form(None, description="Latitude"),
    longitude: Optional[float] = Form(None, description="Longitude"),
    is_default: Optional[bool] = Form(None, description="Set as default address"),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """Update existing address - Form fields."""
    return crud.update_address_for_user(
        db=db,
        address_id=address_id,
        user_id=current_user.user_id,
        address_type=address_type,
        full_name=full_name,
        phone_number=phone_number,
        address_line1=address_line1,
        address_line2=address_line2,
        city=city,
        state=state,
        postal_code=postal_code,
        latitude=latitude,
        longitude=longitude,
        is_default=is_default
    )


@router.delete("/addresses/{address_id}", status_code=status.HTTP_200_OK)
async def delete_my_address(
    address_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """Delete address."""
    return crud.delete_address_for_user(db, address_id, current_user.user_id)


@router.post("/addresses/{address_id}/set-default", response_model=AddressResponse)
async def set_address_as_default(
    address_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """Set address as default."""
    return crud.set_default_address_for_user(db, current_user.user_id, address_id)
