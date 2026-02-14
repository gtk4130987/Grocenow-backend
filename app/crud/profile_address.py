from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from fastapi import HTTPException, status, UploadFile
from app.models.user import User, UserAddress
from app.schemas.user import UserUpdate
from app.utils.github_storage import github_storage, generate_unique_filename
from fastapi import HTTPException, status, UploadFile


def is_valid_value(value: Optional[str]) -> bool:
    """Check if value is valid (not empty, not placeholder)."""
    if value is None:
        return False
    value = value.strip()
    if not value or value.lower() in ["string", "none", ""]:
        return False
    return True


def is_valid_value(value: Optional[str]) -> bool:
    """Check if value is valid (not empty, not placeholder)."""
    if value is None:
        return False
    value = value.strip()
    if not value or value.lower() in ["string", "none", ""]:
        return False
    return True


from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.models.user import User  # Adjust import as per your structure

MAX_IMAGE_SIZE = 10 * 1024 * 1024  # 10 MB
ALLOWED_IMAGE_FORMATS = {".jpg", ".jpeg", ".png", ".webp"}

async def update_profile(
    db: Session,
    user_id: int,
    first_name: Optional[str] = None,
    last_name: Optional[str] = None,
    phone_number: Optional[str] = None,
    profile_image: Optional[str] = None,
    profile_photo: Optional[UploadFile] = None
) -> User:
    """Update user profile with form fields and optional profile photo upload."""
    
    import logging
    import uuid
    import time
    logger = logging.getLogger(__name__)
    
    def is_valid_value(value: Optional[str]) -> bool:
        """Check if value is valid (not empty, not placeholder)."""
        if value is None:
            return False
        value = value.strip()
        if not value or value.lower() in ["string", "none", ""]:
            return False
        return True
    
    def is_valid_file(file: Optional[UploadFile]) -> bool:
        """Check if uploaded file is valid and is an allowed image type with size limit."""
        if file is None:
            logger.info("File is None")
            return False
        
        if not hasattr(file, 'filename'):
            logger.info(f"File has no filename attribute: {type(file)}")
            return False
        
        if not file.filename or file.filename == "":
            logger.info("File has no filename")
            return False
        
        if file.filename.lower() in ["string", "none"]:
            logger.info("File has placeholder filename")
            return False
        
        # Check file size if available
        if hasattr(file, 'size') and file.size == 0:
            logger.info("File size is 0")
            return False
        
        # Check file extension
        file_extension = "." + file.filename.split(".")[-1].lower()
        if file_extension not in ALLOWED_IMAGE_FORMATS:
            logger.info(f"File format not allowed: {file_extension}")
            return False
        
        logger.info(f"✓ Valid file detected: {file.filename}")
        return True

    user = db.query(User).filter(User.user_id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="User not found"
        )
    
    update_data = {}
    
    # Handle text field updates
    if is_valid_value(first_name):
        update_data["first_name"] = first_name.strip()
    if is_valid_value(last_name):
        update_data["last_name"] = last_name.strip()
    if is_valid_value(phone_number):
        update_data["phone_number"] = phone_number.strip()
    if is_valid_value(profile_image):
        update_data["profile_image"] = profile_image.strip()
    
    # Handle profile photo file upload
    if is_valid_file(profile_photo):
        logger.info("Processing file upload...")
        try:
            # Read file content
            file_content = await profile_photo.read()
            logger.info(f"File content read: {len(file_content)} bytes")
            
            # Skip if file is empty
            if not file_content or len(file_content) == 0:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Uploaded file is empty"
                )
            
            # Check file size
            if len(file_content) > MAX_IMAGE_SIZE:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Image size exceeds 10 MB limit"
                )
            
            # Import storage utilities
            from app.utils.github_storage import github_storage, generate_unique_filename
            
            # Generate unique filename with timestamp
            unique_filename = generate_unique_filename(
                profile_photo.filename, 
                "user", 
                user_id
            )
            
            logger.info(f"Generated unique filename: {unique_filename}")
            
            # Store old image URL for deletion
            old_profile_image = None
            if user.profile_image and user.profile_image.startswith("http"):
                old_profile_image = user.profile_image
                logger.info(f"Old profile image to delete: {old_profile_image}")
            
            # Upload new image to GitHub
            profile_image_url = github_storage.upload_image(
                file_content=file_content,
                file_name=unique_filename,
                folder="users"
            )
            
            if not profile_image_url:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Failed to upload image to GitHub storage"
                )
            
            logger.info(f"✓ Image uploaded successfully: {profile_image_url}")
            
            # Delete old profile image after successful upload
            if old_profile_image:
                logger.info(f"Attempting to delete old image: {old_profile_image}")
                deletion_success = github_storage.delete_file(old_profile_image)
                if deletion_success:
                    logger.info("✓ Old image deleted successfully")
                else:
                    logger.warning(f"⚠ Failed to delete old profile image: {old_profile_image}")
            
            # Add uploaded image URL to update data
            update_data["profile_image"] = profile_image_url
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"✗ Error in file upload: {str(e)}")
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error uploading profile photo: {str(e)}"
            )
    else:
        logger.info("No valid file to upload")
    
    # Check if any updates were provided
    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No valid fields provided for update"
        )
    
    logger.info(f"Applying updates: {list(update_data.keys())}")
    
    # Apply updates to user
    for field, value in update_data.items():
        setattr(user, field, value)
    
    db.commit()
    db.refresh(user)
    
    logger.info(f"✓ User updated successfully. New profile_image: {user.profile_image}")
    return user


async def upload_profile_photo(db: Session, user_id: int, file: UploadFile) -> User:
    """Upload user profile photo."""
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File must be an image"
        )
    
    # TODO: Implement actual file upload to cloud storage (AWS S3, Cloudinary, etc.)
    # For now, use placeholder
    profile_image_url = f"https://example.com/uploads/{user_id}/{file.filename}"
    
    user = db.query(User).filter(User.user_id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    
    user.profile_image = profile_image_url
    db.commit()
    db.refresh(user)
    return user


def get_user_addresses(db: Session, user_id: int) -> List[UserAddress]:
    """Get all addresses for user."""
    return db.query(UserAddress).filter(UserAddress.user_id == user_id).all()


def create_address_for_user(
    db: Session,
    user_id: int,
    address_type: str,
    full_name: str,
    phone_number: str,
    address_line1: str,
    address_line2: Optional[str],
    city: str,
    state: str,
    postal_code: str,
    country_code: str,
    latitude: Optional[float],
    longitude: Optional[float],
    is_default: bool
) -> UserAddress:
    """Create new address for user."""
    
    # If setting as default, unset other default addresses for this user
    if is_default:
        db.query(UserAddress).filter(
            UserAddress.user_id == user_id,
            UserAddress.is_default == True
        ).update({"is_default": False})
    
    address = UserAddress(
        user_id=user_id,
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
    
    db.add(address)
    db.commit()
    db.refresh(address)
    return address



def is_valid_value(value: Optional[str]) -> bool:
    """Check if value is valid (not empty, not placeholder)."""
    if value is None:
        return False
    value = value.strip()
    if not value or value.lower() in ["string", "none", ""]:
        return False
    return True


def update_address_for_user(
    db: Session,
    address_id: int,
    user_id: int,
    address_type: Optional[str] = None,
    full_name: Optional[str] = None,
    phone_number: Optional[str] = None,
    address_line1: Optional[str] = None,
    address_line2: Optional[str] = None,
    city: Optional[str] = None,
    state: Optional[str] = None,
    postal_code: Optional[str] = None,
    latitude: Optional[float] = None,
    longitude: Optional[float] = None,
    is_default: Optional[bool] = None
) -> UserAddress:
    """Update existing address."""
    address = db.query(UserAddress).filter(
        UserAddress.address_id == address_id,
        UserAddress.user_id == user_id
    ).first()
    
    if not address:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Address not found or doesn't belong to you"
        )
    
    # Build update data
    update_data = {}
    if is_valid_value(address_type):
        update_data["address_type"] = address_type.strip()
    if is_valid_value(full_name):
        update_data["full_name"] = full_name.strip()
    if is_valid_value(phone_number):
        update_data["phone_number"] = phone_number.strip()
    if is_valid_value(address_line1):
        update_data["address_line1"] = address_line1.strip()
    if address_line2 is not None:
        update_data["address_line2"] = address_line2.strip() if address_line2 else None
    if is_valid_value(city):
        update_data["city"] = city.strip()
    if is_valid_value(state):
        update_data["state"] = state.strip()
    if is_valid_value(postal_code):
        update_data["postal_code"] = postal_code.strip()
    if latitude is not None:
        update_data["latitude"] = latitude
    if longitude is not None:
        update_data["longitude"] = longitude
    if is_default is not None:
        update_data["is_default"] = is_default
    
    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No valid fields provided for update"
        )
    
    # If setting as default, unset other defaults
    if update_data.get("is_default", False):
        db.query(UserAddress).filter(
            UserAddress.user_id == user_id,
            UserAddress.is_default == True
        ).update({"is_default": False})
    
    for field, value in update_data.items():
        setattr(address, field, value)
    
    db.commit()
    db.refresh(address)
    return address



def delete_address_for_user(db: Session, address_id: int, user_id: int) -> dict:
    """Delete address."""
    address = db.query(UserAddress).filter(
        UserAddress.address_id == address_id,
        UserAddress.user_id == user_id
    ).first()
    
    if not address:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Address not found or doesn't belong to you"
        )
    
    db.delete(address)
    db.commit()
    
    return {
        "message": "Address deleted successfully",
        "address_id": address_id,
        "deleted": True
    }


def set_default_address_for_user(db: Session, user_id: int, address_id: int) -> UserAddress:
    """Set address as default."""
    address = db.query(UserAddress).filter(
        UserAddress.address_id == address_id,
        UserAddress.user_id == user_id
    ).first()
    
    if not address:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Address not found or doesn't belong to you"
        )
    
    # Unset all defaults for this user
    db.query(UserAddress).filter(
        UserAddress.user_id == user_id,
        UserAddress.is_default == True
    ).update({"is_default": False})
    
    # Set new default
    address.is_default = True
    db.commit()
    db.refresh(address)
    return address
