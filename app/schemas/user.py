from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
import re


class UserBase(BaseModel):
    """User base schema."""
    email: EmailStr
    first_name: str = Field(..., min_length=1, max_length=100)
    last_name: str = Field(..., min_length=1, max_length=100)
    phone_number: Optional[str] = Field(None, min_length=10, max_length=20)

class UserSignup:
    @staticmethod
    def validate_password(password: str) -> None:
        if len(password) < 8 or len(password) > 100:
            raise ValueError("Password must be 8-100 characters")
        if not re.search(r"[A-Z]", password):
            raise ValueError("Password must contain at least one uppercase letter")
        if not re.search(r"[a-z]", password):
            raise ValueError("Password must contain at least one lowercase letter")
        if not re.search(r"\d", password):
            raise ValueError("Password must contain at least one digit")
        if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
            raise ValueError("Password must contain at least one special character")

    @staticmethod
    def validate_phone(phone: Optional[str]) -> None:
        if phone and not re.match(r"^\+?[1-9]\d{9,14}$", phone):
            raise ValueError("Invalid phone number format")

    @staticmethod
    def validate_email(email: str) -> None:
        if not re.match(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$", email):
            raise ValueError("Invalid email format")


class UserResponse(BaseModel):
    user_id: int
    email: str
    first_name: str
    last_name: str
    phone_number: Optional[str]
    profile_image: Optional[str]
    is_active: bool
    last_login: Optional[datetime]
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True


class UserUpdate(BaseModel):
    """User update schema - all fields optional for partial updates."""
    email: Optional[EmailStr] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone_number: Optional[str] = None
    profile_image: Optional[str] = None


class AddressCreate(BaseModel):
    """Address creation schema."""
    address_type: str = Field(..., description="home, work, or other")
    full_name: str = Field(..., min_length=1, max_length=200)
    phone_number: str = Field(..., min_length=10, max_length=20)
    address_line1: str = Field(..., min_length=5, max_length=255)
    address_line2: Optional[str] = Field(None, max_length=255)
    city: str = Field(..., min_length=1, max_length=100)
    state: str = Field(..., min_length=1, max_length=100)
    postal_code: str = Field(..., min_length=5, max_length=20)
    country_code: str = Field(default="IN", max_length=5)
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    is_default: bool = False


class AddressUpdate(BaseModel):
    """Address update schema."""
    address_type: Optional[str] = None
    full_name: Optional[str] = Field(None, min_length=1, max_length=200)
    phone_number: Optional[str] = Field(None, min_length=10, max_length=20)
    address_line1: Optional[str] = Field(None, min_length=5, max_length=255)
    address_line2: Optional[str] = Field(None, max_length=255)
    city: Optional[str] = Field(None, min_length=1, max_length=100)
    state: Optional[str] = Field(None, min_length=1, max_length=100)
    postal_code: Optional[str] = Field(None, min_length=5, max_length=20)
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    is_default: Optional[bool] = None


class AddressResponse(BaseModel):
    """Address response schema."""
    address_id: int
    user_id: int
    address_type: str
    full_name: str
    phone_number: str
    address_line1: str
    address_line2: Optional[str]
    city: str
    state: str
    postal_code: str
    country_code: str
    latitude: Optional[float]
    longitude: Optional[float]
    is_default: bool
    created_at: datetime
    updated_at: datetime
    
    model_config = {"from_attributes": True}


from pydantic import field_validator
from typing import Optional

class ProfileUpdateForm:
    """Custom form handler for profile updates with optional file."""
    
    def __init__(
        self,
        first_name: Optional[str] = None,
        last_name: Optional[str] = None,
        phone_number: Optional[str] = None,
        profile_image: Optional[str] = None,
    ):
        self.first_name = first_name
        self.last_name = last_name
        self.phone_number = phone_number
        self.profile_image = profile_image
