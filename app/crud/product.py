from typing import List, Optional
from sqlalchemy.orm import Session
from fastapi import HTTPException, status, UploadFile
from app.models.product import Category, SubCategory, Brand, Product, ProductVariant, ProductImage
from app.utils.github_storage import github_storage, generate_unique_filename
from decimal import Decimal


def is_valid_value(value: Optional[str]) -> bool:
    """Check if value is valid (not empty, not placeholder)."""
    if value is None:
        return False
    value = value.strip()
    if not value or value.lower() in ["string", "none", ""]:
        return False
    return True


async def upload_image_to_github(file: UploadFile, folder: str, filename: str) -> Optional[str]:
    """Upload image to GitHub and return URL."""
    try:
        content = await file.read()
        url = github_storage.upload_image(content, filename, folder)
        return url
    except Exception as e:
        print(f"Error uploading image: {e}")
        return None



def get_category_by_id(db: Session, category_id: int) -> Optional[Category]:
    """Get category by ID."""
    return db.query(Category).filter(Category.category_id == category_id).first()


def get_all_categories(db: Session, skip: int = 0, limit: int = 100) -> List[Category]:
    """Get all active categories."""
    return db.query(Category).filter(Category.is_active == True).offset(skip).limit(limit).all()


async def create_category(
    db: Session,
    name: str,
    description: Optional[str],
    image: Optional[UploadFile]
) -> Category:
    """Create new category with optional image."""
    # Check if category name already exists
    existing = db.query(Category).filter(Category.name == name).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Category with this name already exists"
        )
    
    category = Category(name=name, description=description)
    db.add(category)
    db.commit()
    db.refresh(category)
    
    # Upload image if provided
    if image and image.filename:
        try:
            filename = generate_unique_filename(image.filename, "category", category.category_id)
            image_url = await upload_image_to_github(image, "categories", filename)
            if image_url:
                category.image_url = image_url
                db.commit()
                db.refresh(category)
        except Exception as e:
            # If image upload fails, still return category
            print(f"Image upload failed: {e}")
    
    return category


async def update_category(
    db: Session,
    category_id: int,
    name: Optional[str],
    description: Optional[str],
    image: Optional[UploadFile]
) -> Category:
    """Update category with optional image replacement."""
    category = get_category_by_id(db, category_id)
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )
    
    # Update fields
    if is_valid_value(name):
        category.name = name.strip()
    if description is not None:
        category.description = description.strip() if description else None
    
    # Handle image update
    if image and image.filename:
        try:
            # Delete old image
            if category.image_url:
                github_storage.delete_image(category.image_url)
            
            # Upload new image
            filename = generate_unique_filename(image.filename, "category", category.category_id)
            image_url = await upload_image_to_github(image, "categories", filename)
            if image_url:
                category.image_url = image_url
        except Exception as e:
            print(f"Image update failed: {e}")
    
    db.commit()
    db.refresh(category)
    return category


def delete_category(db: Session, category_id: int) -> dict:
    """Delete category and its image."""
    category = get_category_by_id(db, category_id)
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )
    
    # Delete image from GitHub
    if category.image_url:
        github_storage.delete_image(category.image_url)
    
    db.delete(category)
    db.commit()
    
    return {"message": "Category deleted successfully", "category_id": category_id}



def get_subcategory_by_id(db: Session, subcategory_id: int) -> Optional[SubCategory]:
    """Get subcategory by ID."""
    return db.query(SubCategory).filter(SubCategory.subcategory_id == subcategory_id).first()


def get_subcategories_by_category(db: Session, category_id: int) -> List[SubCategory]:
    """Get all subcategories for a category."""
    return db.query(SubCategory).filter(
        SubCategory.category_id == category_id,
        SubCategory.is_active == True
    ).all()


async def create_subcategory(
    db: Session,
    category_id: int,
    name: str,
    description: Optional[str],
    hsn_code: Optional[str],
    image: Optional[UploadFile]
) -> SubCategory:
    """Create new subcategory with optional image."""
    # Verify category exists
    category = get_category_by_id(db, category_id)
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Parent category not found"
        )
    
    subcategory = SubCategory(
        category_id=category_id,
        name=name,
        description=description,
        hsn_code=hsn_code
    )
    db.add(subcategory)
    db.commit()
    db.refresh(subcategory)
    
    # Upload image if provided
    if image and image.filename:
        try:
            filename = generate_unique_filename(image.filename, "subcategory", subcategory.subcategory_id)
            image_url = await upload_image_to_github(image, "subcategories", filename)
            if image_url:
                subcategory.image_url = image_url
                db.commit()
                db.refresh(subcategory)
        except Exception as e:
            print(f"Image upload failed: {e}")
    
    return subcategory


async def update_subcategory(
    db: Session,
    subcategory_id: int,
    name: Optional[str],
    description: Optional[str],
    hsn_code: Optional[str],
    image: Optional[UploadFile]
) -> SubCategory:
    """Update subcategory with optional image replacement."""
    subcategory = get_subcategory_by_id(db, subcategory_id)
    if not subcategory:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subcategory not found"
        )
    
    # Update fields
    if is_valid_value(name):
        subcategory.name = name.strip()
    if description is not None:
        subcategory.description = description.strip() if description else None
    if is_valid_value(hsn_code):
        subcategory.hsn_code = hsn_code.strip()
    
    # Handle image update
    if image and image.filename:
        try:
            if subcategory.image_url:
                github_storage.delete_image(subcategory.image_url)
            
            filename = generate_unique_filename(image.filename, "subcategory", subcategory.subcategory_id)
            image_url = await upload_image_to_github(image, "subcategories", filename)
            if image_url:
                subcategory.image_url = image_url
        except Exception as e:
            print(f"Image update failed: {e}")
    
    db.commit()
    db.refresh(subcategory)
    return subcategory


def delete_subcategory(db: Session, subcategory_id: int) -> dict:
    """Delete subcategory and its image."""
    subcategory = get_subcategory_by_id(db, subcategory_id)
    if not subcategory:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subcategory not found"
        )
    
    if subcategory.image_url:
        github_storage.delete_image(subcategory.image_url)
    
    db.delete(subcategory)
    db.commit()
    
    return {"message": "Subcategory deleted successfully", "subcategory_id": subcategory_id}



def get_brand_by_id(db: Session, brand_id: int) -> Optional[Brand]:
    """Get brand by ID."""
    return db.query(Brand).filter(Brand.brand_id == brand_id).first()


def get_all_brands(db: Session, skip: int = 0, limit: int = 100) -> List[Brand]:
    """Get all active brands."""
    return db.query(Brand).filter(Brand.is_active == True).offset(skip).limit(limit).all()


async def create_brand(
    db: Session,
    name: str,
    description: Optional[str],
    website_url: Optional[str],
    logo: Optional[UploadFile]
) -> Brand:
    """Create new brand with optional logo."""
    # Check if brand name already exists
    existing = db.query(Brand).filter(Brand.name == name).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Brand with this name already exists"
        )
    
    brand = Brand(name=name, description=description, website_url=website_url)
    db.add(brand)
    db.commit()
    db.refresh(brand)
    
    # Upload logo if provided
    if logo and logo.filename:
        try:
            filename = generate_unique_filename(logo.filename, "brand", brand.brand_id)
            logo_url = await upload_image_to_github(logo, "brands", filename)
            if logo_url:
                brand.logo_url = logo_url
                db.commit()
                db.refresh(brand)
        except Exception as e:
            print(f"Logo upload failed: {e}")
    
    return brand


async def update_brand(
    db: Session,
    brand_id: int,
    name: Optional[str],
    description: Optional[str],
    website_url: Optional[str],
    logo: Optional[UploadFile]
) -> Brand:
    """Update brand with optional logo replacement."""
    brand = get_brand_by_id(db, brand_id)
    if not brand:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Brand not found"
        )
    
    # Update fields
    if is_valid_value(name):
        brand.name = name.strip()
    if description is not None:
        brand.description = description.strip() if description else None
    if is_valid_value(website_url):
        brand.website_url = website_url.strip()
    
    # Handle logo update
    if logo and logo.filename:
        try:
            if brand.logo_url:
                github_storage.delete_image(brand.logo_url)
            
            filename = generate_unique_filename(logo.filename, "brand", brand.brand_id)
            logo_url = await upload_image_to_github(logo, "brands", filename)
            if logo_url:
                brand.logo_url = logo_url
        except Exception as e:
            print(f"Logo update failed: {e}")
    
    db.commit()
    db.refresh(brand)
    return brand


def delete_brand(db: Session, brand_id: int) -> dict:
    """Delete brand and its logo."""
    brand = get_brand_by_id(db, brand_id)
    if not brand:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Brand not found"
        )
    
    if brand.logo_url:
        github_storage.delete_image(brand.logo_url)
    
    db.delete(brand)
    db.commit()
    
    return {"message": "Brand deleted successfully", "brand_id": brand_id}


def get_product_by_id(db: Session, product_id: int) -> Optional[Product]:
    """Get product by ID with variants and images."""
    return db.query(Product).filter(Product.product_id == product_id).first()


def get_all_products(db: Session, skip: int = 0, limit: int = 100) -> List[Product]:
    """Get all active products."""
    return db.query(Product).filter(Product.is_active == True).offset(skip).limit(limit).all()


async def create_product(
    db: Session,
    category_id: int,
    subcategory_id: Optional[int],
    brand_id: Optional[int],
    name: str,
    description: Optional[str],
    product_images: Optional[List[UploadFile]]
) -> Product:
    """Create new product with optional images."""
    # Verify category exists
    category = get_category_by_id(db, category_id)
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )
    
    # Verify subcategory if provided
    if subcategory_id:
        subcategory = get_subcategory_by_id(db, subcategory_id)
        if not subcategory:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Subcategory not found"
            )
    
    # Verify brand if provided
    if brand_id:
        brand = get_brand_by_id(db, brand_id)
        if not brand:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Brand not found"
            )
    
    product = Product(
        category_id=category_id,
        subcategory_id=subcategory_id,
        brand_id=brand_id,
        name=name,
        description=description
    )
    db.add(product)
    db.commit()
    db.refresh(product)
    
    # Upload product images if provided
    if product_images:
        for idx, image in enumerate(product_images):
            if image and image.filename:
                try:
                    filename = generate_unique_filename(image.filename, "product", product.product_id)
                    image_url = await upload_image_to_github(image, "products", filename)
                    if image_url:
                        product_image = ProductImage(
                            product_id=product.product_id,
                            image_url=image_url,
                            is_primary=(idx == 0)  # First image is primary
                        )
                        db.add(product_image)
                except Exception as e:
                    print(f"Image upload failed: {e}")
        
        db.commit()
        db.refresh(product)
    
    return product


async def update_product(
    db: Session,
    product_id: int,
    name: Optional[str],
    description: Optional[str],
    category_id: Optional[int],
    subcategory_id: Optional[int],
    brand_id: Optional[int],
    product_images: Optional[List[UploadFile]]
) -> Product:
    """Update product with optional new images."""
    product = get_product_by_id(db, product_id)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    # Update fields
    if is_valid_value(name):
        product.name = name.strip()
    if description is not None:
        product.description = description.strip() if description else None
    if category_id is not None:
        category = get_category_by_id(db, category_id)
        if not category:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
        product.category_id = category_id
    if subcategory_id is not None:
        if subcategory_id > 0:
            subcategory = get_subcategory_by_id(db, subcategory_id)
            if not subcategory:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Subcategory not found")
        product.subcategory_id = subcategory_id
    if brand_id is not None:
        if brand_id > 0:
            brand = get_brand_by_id(db, brand_id)
            if not brand:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Brand not found")
        product.brand_id = brand_id
    
    # Add new images if provided
    if product_images:
        for image in product_images:
            if image and image.filename:
                try:
                    filename = generate_unique_filename(image.filename, "product", product.product_id)
                    image_url = await upload_image_to_github(image, "products", filename)
                    if image_url:
                        product_image = ProductImage(
                            product_id=product.product_id,
                            image_url=image_url,
                            is_primary=False
                        )
                        db.add(product_image)
                except Exception as e:
                    print(f"Image upload failed: {e}")
    
    db.commit()
    db.refresh(product)
    return product


def delete_product(db: Session, product_id: int) -> dict:
    """Delete product and all its images."""
    product = get_product_by_id(db, product_id)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    # Delete all product images from GitHub
    product_images = db.query(ProductImage).filter(ProductImage.product_id == product_id).all()
    for img in product_images:
        if img.image_url:
            github_storage.delete_image(img.image_url)
    
    db.delete(product)
    db.commit()
    
    return {"message": "Product deleted successfully", "product_id": product_id}



def create_product_variant(
    db: Session,
    product_id: int,
    variant_name: str,
    price: Decimal,
    cost_price: Optional[Decimal],
    quantity: int,
    barcode: Optional[str],
    hsn_code: Optional[str],
    gst_rate: Decimal,
    is_default: bool
) -> ProductVariant:
    """Create new product variant."""
    # Verify product exists
    product = get_product_by_id(db, product_id)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    # If setting as default, unset other defaults for this product
    if is_default:
        db.query(ProductVariant).filter(
            ProductVariant.product_id == product_id,
            ProductVariant.is_default == True
        ).update({"is_default": False})
    
    variant = ProductVariant(
        product_id=product_id,
        variant_name=variant_name,
        price=price,
        cost_price=cost_price,
        quantity=quantity,
        barcode=barcode,
        hsn_code=hsn_code,
        gst_rate=gst_rate,
        is_default=is_default
    )
    db.add(variant)
    db.commit()
    db.refresh(variant)
    return variant


def update_product_variant(
    db: Session,
    variant_id: int,
    variant_name: Optional[str],
    price: Optional[Decimal],
    cost_price: Optional[Decimal],
    quantity: Optional[int],
    barcode: Optional[str],
    hsn_code: Optional[str],
    gst_rate: Optional[Decimal],
    is_default: Optional[bool]
) -> ProductVariant:
    """Update product variant."""
    variant = db.query(ProductVariant).filter(ProductVariant.variant_id == variant_id).first()
    if not variant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Variant not found"
        )
    
    # Update fields
    if is_valid_value(variant_name):
        variant.variant_name = variant_name.strip()
    if price is not None:
        variant.price = price
    if cost_price is not None:
        variant.cost_price = cost_price
    if quantity is not None:
        variant.quantity = quantity
    if is_valid_value(barcode):
        variant.barcode = barcode.strip()
    if is_valid_value(hsn_code):
        variant.hsn_code = hsn_code.strip()
    if gst_rate is not None:
        variant.gst_rate = gst_rate
    if is_default is not None:
        if is_default:
            # Unset other defaults for this product
            db.query(ProductVariant).filter(
                ProductVariant.product_id == variant.product_id,
                ProductVariant.is_default == True
            ).update({"is_default": False})
        variant.is_default = is_default
    
    db.commit()
    db.refresh(variant)
    return variant


def delete_product_variant(db: Session, variant_id: int) -> dict:
    """Delete product variant."""
    variant = db.query(ProductVariant).filter(ProductVariant.variant_id == variant_id).first()
    if not variant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Variant not found"
        )
    
    db.delete(variant)
    db.commit()
    
    return {"message": "Variant deleted successfully", "variant_id": variant_id}


def delete_product_image(db: Session, image_id: int) -> dict:
    """Delete product image."""
    image = db.query(ProductImage).filter(ProductImage.image_id == image_id).first()
    if not image:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Image not found"
        )
    
    # Delete from GitHub
    if image.image_url:
        github_storage.delete_image(image.image_url)
    
    db.delete(image)
    db.commit()
    
    return {"message": "Image deleted successfully", "image_id": image_id}
