from typing import Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.orm import Session
from decimal import Decimal
from app.core.database import get_db
from app.api.deps import get_current_admin
from app.schemas.product import (
    CategoryResponse, 
    SubCategoryResponse, 
    BrandResponse, 
    ProductResponse,
    ProductVariantResponse
)
from app.models.user import User
from app.crud import product as crud


router = APIRouter()

@router.post("/categories", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED)
async def create_category(
    name: str = Form(..., description="Category name"),
    description: Optional[str] = Form(None, description="Category description"),
    image: Optional[UploadFile] = File(None, description="Category image"),
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
) -> Any:
    """Create category with optional image upload."""
    return await crud.create_category(db, name, description, image)


@router.get("/categories", response_model=List[CategoryResponse])
def list_categories(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
) -> Any:
    """List all active categories."""
    return crud.get_all_categories(db, skip, limit)


@router.get("/categories/{category_id}", response_model=CategoryResponse)
def get_category(
    category_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
) -> Any:
    """Get category by ID."""
    category = crud.get_category_by_id(db, category_id)
    if not category:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
    return category


@router.put("/categories/{category_id}", response_model=CategoryResponse)
async def update_category(
    category_id: int,
    name: Optional[str] = Form(None, description="Category name"),
    description: Optional[str] = Form(None, description="Category description"),
    image: Optional[UploadFile] = File(None, description="Category image"),
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
) -> Any:
    """Update category with optional image replacement."""
    return await crud.update_category(db, category_id, name, description, image)


@router.delete("/categories/{category_id}", status_code=status.HTTP_200_OK)
def delete_category(
    category_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
) -> Any:
    """Delete category and its image."""
    return crud.delete_category(db, category_id)



@router.post("/subcategories", response_model=SubCategoryResponse, status_code=status.HTTP_201_CREATED)
async def create_subcategory(
    category_id: int = Form(..., description="Parent category ID"),
    name: str = Form(..., description="Subcategory name"),
    description: Optional[str] = Form(None, description="Subcategory description"),
    hsn_code: Optional[str] = Form(None, description="HSN code"),
    image: Optional[UploadFile] = File(None, description="Subcategory image"),
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
) -> Any:
    """Create subcategory with optional image upload."""
    return await crud.create_subcategory(db, category_id, name, description, hsn_code, image)


@router.get("/categories/{category_id}/subcategories", response_model=List[SubCategoryResponse])
def list_subcategories_by_category(
    category_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
) -> Any:
    """List all subcategories for a category."""
    return crud.get_subcategories_by_category(db, category_id)


@router.get("/subcategories/{subcategory_id}", response_model=SubCategoryResponse)
def get_subcategory(
    subcategory_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
) -> Any:
    """Get subcategory by ID."""
    subcategory = crud.get_subcategory_by_id(db, subcategory_id)
    if not subcategory:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Subcategory not found")
    return subcategory


@router.put("/subcategories/{subcategory_id}", response_model=SubCategoryResponse)
async def update_subcategory(
    subcategory_id: int,
    name: Optional[str] = Form(None, description="Subcategory name"),
    description: Optional[str] = Form(None, description="Subcategory description"),
    hsn_code: Optional[str] = Form(None, description="HSN code"),
    image: Optional[UploadFile] = File(None, description="Subcategory image"),
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
) -> Any:
    """Update subcategory with optional image replacement."""
    return await crud.update_subcategory(db, subcategory_id, name, description, hsn_code, image)


@router.delete("/subcategories/{subcategory_id}", status_code=status.HTTP_200_OK)
def delete_subcategory(
    subcategory_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
) -> Any:
    """Delete subcategory and its image."""
    return crud.delete_subcategory(db, subcategory_id)



@router.post("/brands", response_model=BrandResponse, status_code=status.HTTP_201_CREATED)
async def create_brand(
    name: str = Form(..., description="Brand name"),
    description: Optional[str] = Form(None, description="Brand description"),
    website_url: Optional[str] = Form(None, description="Brand website URL"),
    logo: Optional[UploadFile] = File(None, description="Brand logo"),
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
) -> Any:
    """Create brand with optional logo upload."""
    return await crud.create_brand(db, name, description, website_url, logo)


@router.get("/brands", response_model=List[BrandResponse])
def list_brands(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
) -> Any:
    """List all active brands."""
    return crud.get_all_brands(db, skip, limit)


@router.get("/brands/{brand_id}", response_model=BrandResponse)
def get_brand(
    brand_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
) -> Any:
    """Get brand by ID."""
    brand = crud.get_brand_by_id(db, brand_id)
    if not brand:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Brand not found")
    return brand


@router.put("/brands/{brand_id}", response_model=BrandResponse)
async def update_brand(
    brand_id: int,
    name: Optional[str] = Form(None, description="Brand name"),
    description: Optional[str] = Form(None, description="Brand description"),
    website_url: Optional[str] = Form(None, description="Brand website URL"),
    logo: Optional[UploadFile] = File(None, description="Brand logo"),
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
) -> Any:
    """Update brand with optional logo replacement."""
    return await crud.update_brand(db, brand_id, name, description, website_url, logo)


@router.delete("/brands/{brand_id}", status_code=status.HTTP_200_OK)
def delete_brand(
    brand_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
) -> Any:
    """Delete brand and its logo."""
    return crud.delete_brand(db, brand_id)


@router.post("/products", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
async def create_product(
    category_id: int = Form(..., description="Category ID"),
    name: str = Form(..., description="Product name"),
    subcategory_id: Optional[int] = Form(None, description="Subcategory ID"),
    brand_id: Optional[int] = Form(None, description="Brand ID"),
    description: Optional[str] = Form(None, description="Product description"),
    product_images: Optional[List[UploadFile]] = File(None, description="Product images"),
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
) -> Any:
    """Create product with optional images."""
    return await crud.create_product(
        db, category_id, subcategory_id, brand_id, name, description, product_images
    )


@router.get("/products", response_model=List[ProductResponse])
def list_products(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
) -> Any:
    """List all active products."""
    return crud.get_all_products(db, skip, limit)


@router.get("/products/{product_id}", response_model=ProductResponse)
def get_product(
    product_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
) -> Any:
    """Get product by ID with variants and images."""
    product = crud.get_product_by_id(db, product_id)
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    return product


@router.put("/products/{product_id}", response_model=ProductResponse)
async def update_product(
    product_id: int,
    name: Optional[str] = Form(None, description="Product name"),
    description: Optional[str] = Form(None, description="Product description"),
    category_id: Optional[int] = Form(None, description="Category ID"),
    subcategory_id: Optional[int] = Form(None, description="Subcategory ID"),
    brand_id: Optional[int] = Form(None, description="Brand ID"),
    product_images: Optional[List[UploadFile]] = File(None, description="Additional product images"),
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
) -> Any:
    """Update product with optional additional images."""
    return await crud.update_product(
        db, product_id, name, description, category_id, subcategory_id, brand_id, product_images
    )


@router.delete("/products/{product_id}", status_code=status.HTTP_200_OK)
def delete_product(
    product_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
) -> Any:
    """Delete product and all its images."""
    return crud.delete_product(db, product_id)



@router.post("/products/{product_id}/variants", response_model=ProductVariantResponse, status_code=status.HTTP_201_CREATED)
def create_variant(
    product_id: int,
    variant_name: str = Form(..., description="Variant name (e.g., 1kg, 500g)"),
    price: Decimal = Form(..., description="Selling price"),
    cost_price: Optional[Decimal] = Form(None, description="Cost price"),
    quantity: int = Form(0, description="Stock quantity"),
    barcode: Optional[str] = Form(None, description="Barcode"),
    hsn_code: Optional[str] = Form(None, description="HSN code"),
    gst_rate: Decimal = Form(Decimal("0.00"), description="GST rate"),
    is_default: bool = Form(False, description="Set as default variant"),
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
) -> Any:
    """Create product variant."""
    return crud.create_product_variant(
        db, product_id, variant_name, price, cost_price, quantity, 
        barcode, hsn_code, gst_rate, is_default
    )


@router.put("/variants/{variant_id}", response_model=ProductVariantResponse)
def update_variant(
    variant_id: int,
    variant_name: Optional[str] = Form(None, description="Variant name"),
    price: Optional[Decimal] = Form(None, description="Selling price"),
    cost_price: Optional[Decimal] = Form(None, description="Cost price"),
    quantity: Optional[int] = Form(None, description="Stock quantity"),
    barcode: Optional[str] = Form(None, description="Barcode"),
    hsn_code: Optional[str] = Form(None, description="HSN code"),
    gst_rate: Optional[Decimal] = Form(None, description="GST rate"),
    is_default: Optional[bool] = Form(None, description="Set as default variant"),
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
) -> Any:
    """Update product variant."""
    return crud.update_product_variant(
        db, variant_id, variant_name, price, cost_price, quantity,
        barcode, hsn_code, gst_rate, is_default
    )


@router.delete("/variants/{variant_id}", status_code=status.HTTP_200_OK)
def delete_variant(
    variant_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
) -> Any:
    """Delete product variant."""
    return crud.delete_product_variant(db, variant_id)


@router.delete("/images/{image_id}", status_code=status.HTTP_200_OK)
def delete_product_image(
    image_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
) -> Any:
    """Delete product image."""
    return crud.delete_product_image(db, image_id)
