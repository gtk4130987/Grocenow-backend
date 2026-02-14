from typing import Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.schemas.product import (
    CategoryResponse,
    SubCategoryResponse,
    BrandResponse,
    ProductResponse
)
from app.models.product import Category, SubCategory, Brand, Product, ProductVariant, ProductImage

router = APIRouter()


@router.get("/categories", response_model=List[CategoryResponse])
def browse_categories(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
) -> Any:
    """
    Browse all active categories with images (Public).
    
    Returns categories with GitHub images.
    """
    return db.query(Category).filter(Category.is_active == True).offset(skip).limit(limit).all()

@router.get("/categories/{category_id}", response_model=CategoryResponse)
def get_category_details(
    category_id: int,
    db: Session = Depends(get_db)
) -> Any:
    """Get category details with image (Public)."""
    category = db.query(Category).filter(
        Category.category_id == category_id,
        Category.is_active == True
    ).first()
    
    if not category:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
    
    return category

@router.get("/categories/{category_id}/products", response_model=List[ProductResponse])
def get_products_by_category(
    category_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    sort_by: Optional[str] = Query(None, regex="^(price_asc|price_desc|name_asc|name_desc|newest)$"),
    db: Session = Depends(get_db)
) -> Any:
    """
    Get all products in a category (Public).
    
    **Returns products with variants and images from GitHub.**
    
    **Sort Options:**
    - price_asc: Low to high price
    - price_desc: High to low price
    - name_asc: A-Z
    - name_desc: Z-A
    - newest: Recently added (default)
    """
    query = db.query(Product).filter(
        Product.category_id == category_id,
        Product.is_active == True
    )
    
    # Sorting
    if sort_by == "price_asc":
        query = query.join(ProductVariant).order_by(ProductVariant.price.asc())
    elif sort_by == "price_desc":
        query = query.join(ProductVariant).order_by(ProductVariant.price.desc())
    elif sort_by == "name_asc":
        query = query.order_by(Product.name.asc())
    elif sort_by == "name_desc":
        query = query.order_by(Product.name.desc())
    else:
        query = query.order_by(Product.created_at.desc())
    
    return query.offset(skip).limit(limit).all()


@router.get("/subcategories", response_model=List[SubCategoryResponse])
def browse_subcategories(
    category_id: Optional[int] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
) -> Any:
    """
    Browse subcategories with images (Public).
    
    Optionally filter by category_id.
    """
    query = db.query(SubCategory).filter(SubCategory.is_active == True)
    
    if category_id:
        query = query.filter(SubCategory.category_id == category_id)
    
    return query.offset(skip).limit(limit).all()

@router.get("/subcategories/{subcategory_id}", response_model=SubCategoryResponse)
def get_subcategory_details(
    subcategory_id: int,
    db: Session = Depends(get_db)
) -> Any:
    """Get subcategory details with image (Public)."""
    subcategory = db.query(SubCategory).filter(
        SubCategory.subcategory_id == subcategory_id,
        SubCategory.is_active == True
    ).first()
    
    if not subcategory:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Subcategory not found")
    
    return subcategory

@router.get("/subcategories/{subcategory_id}/products", response_model=List[ProductResponse])
def get_products_by_subcategory(
    subcategory_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    sort_by: Optional[str] = Query(None, regex="^(price_asc|price_desc|name_asc|name_desc|newest)$"),
    db: Session = Depends(get_db)
) -> Any:
    """
    Get all products in a subcategory (Public).
    
    **Returns products with variants and images.**
    """
    query = db.query(Product).filter(
        Product.subcategory_id == subcategory_id,
        Product.is_active == True
    )
    
    if sort_by == "price_asc":
        query = query.join(ProductVariant).order_by(ProductVariant.price.asc())
    elif sort_by == "price_desc":
        query = query.join(ProductVariant).order_by(ProductVariant.price.desc())
    elif sort_by == "name_asc":
        query = query.order_by(Product.name.asc())
    elif sort_by == "name_desc":
        query = query.order_by(Product.name.desc())
    else:
        query = query.order_by(Product.created_at.desc())
    
    return query.offset(skip).limit(limit).all()


@router.get("/brands", response_model=List[BrandResponse])
def browse_brands(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
) -> Any:
    """
    Browse all brands with logos (Public).
    
    Returns brands with GitHub logo URLs.
    """
    return db.query(Brand).filter(Brand.is_active == True).offset(skip).limit(limit).all()

@router.get("/brands/{brand_id}", response_model=BrandResponse)
def get_brand_details(
    brand_id: int,
    db: Session = Depends(get_db)
) -> Any:
    """Get brand details with logo (Public)."""
    brand = db.query(Brand).filter(
        Brand.brand_id == brand_id,
        Brand.is_active == True
    ).first()
    
    if not brand:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Brand not found")
    
    return brand

@router.get("/brands/{brand_id}/products", response_model=List[ProductResponse])
def get_products_by_brand(
    brand_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    sort_by: Optional[str] = Query(None, regex="^(price_asc|price_desc|name_asc|name_desc|newest)$"),
    db: Session = Depends(get_db)
) -> Any:
    """
    Get all products of a brand (Public).
    
    **Returns products with variants and images.**
    """
    query = db.query(Product).filter(
        Product.brand_id == brand_id,
        Product.is_active == True
    )
    
    if sort_by == "price_asc":
        query = query.join(ProductVariant).order_by(ProductVariant.price.asc())
    elif sort_by == "price_desc":
        query = query.join(ProductVariant).order_by(ProductVariant.price.desc())
    elif sort_by == "name_asc":
        query = query.order_by(Product.name.asc())
    elif sort_by == "name_desc":
        query = query.order_by(Product.name.desc())
    else:
        query = query.order_by(Product.created_at.desc())
    
    return query.offset(skip).limit(limit).all()


@router.get("/products/{product_id}", response_model=ProductResponse)
def get_product_details(
    product_id: int,
    db: Session = Depends(get_db)
) -> Any:
    """
    Get detailed product info with variants and all images (Public).
    
    **Returns:**
    - Product details
    - All variants with prices
    - All images from GitHub
    """
    product = db.query(Product).filter(
        Product.product_id == product_id,
        Product.is_active == True
    ).first()
    
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    
    return product

@router.get("/products/{product_id}/images")
def get_product_images(
    product_id: int,
    db: Session = Depends(get_db)
) -> Any:
    """
    Get all images for a product (Public).
    
    Returns GitHub URLs for all product images.
    """
    images = db.query(ProductImage).filter(
        ProductImage.product_id == product_id
    ).all()
    
    return {
        "product_id": product_id,
        "images": [
            {
                "image_id": img.image_id,
                "image_url": img.image_url,
                "is_primary": img.is_primary
            }
            for img in images
        ]
    }

@router.get("/products/{product_id}/variants")
def get_product_variants(
    product_id: int,
    db: Session = Depends(get_db)
) -> Any:
    """Get all variants for a product (Public)."""
    variants = db.query(ProductVariant).filter(
        ProductVariant.product_id == product_id,
        ProductVariant.is_active == True
    ).all()
    
    return {
        "product_id": product_id,
        "variants": variants
    }


@router.get("/products", response_model=List[ProductResponse])
def search_products(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    category_id: Optional[int] = None,
    subcategory_id: Optional[int] = None,
    brand_id: Optional[int] = None,
    search: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    sort_by: Optional[str] = Query(None, regex="^(price_asc|price_desc|name_asc|name_desc|newest)$"),
    db: Session = Depends(get_db)
) -> Any:
    """
    Search and filter products (Public).
    
    **Filters:**
    - category_id: Filter by category
    - subcategory_id: Filter by subcategory
    - brand_id: Filter by brand
    - search: Search in name/description
    - min_price/max_price: Price range
    - sort_by: Sorting option
    
    **Returns products with variants and images.**
    """
    query = db.query(Product).filter(Product.is_active == True)
    
    if category_id:
        query = query.filter(Product.category_id == category_id)
    
    if subcategory_id:
        query = query.filter(Product.subcategory_id == subcategory_id)
    
    if brand_id:
        query = query.filter(Product.brand_id == brand_id)
    
    if search:
        from sqlalchemy import or_
        query = query.filter(
            or_(
                Product.name.ilike(f"%{search}%"),
                Product.description.ilike(f"%{search}%")
            )
        )
    
    # Price filter
    if min_price or max_price:
        query = query.join(ProductVariant)
        if min_price:
            query = query.filter(ProductVariant.price >= min_price)
        if max_price:
            query = query.filter(ProductVariant.price <= max_price)
    
    # Sorting
    if sort_by == "price_asc":
        query = query.join(ProductVariant).order_by(ProductVariant.price.asc())
    elif sort_by == "price_desc":
        query = query.join(ProductVariant).order_by(ProductVariant.price.desc())
    elif sort_by == "name_asc":
        query = query.order_by(Product.name.asc())
    elif sort_by == "name_desc":
        query = query.order_by(Product.name.desc())
    else:
        query = query.order_by(Product.created_at.desc())
    
    return query.offset(skip).limit(limit).all()

@router.get("/search/suggestions")
def get_search_suggestions(
    q: str = Query(..., min_length=2),
    limit: int = Query(5, ge=1, le=20),
    db: Session = Depends(get_db)
) -> Any:
    """
    Get search suggestions/autocomplete (Public).
    
    Returns product names matching the query.
    """
    products = db.query(Product.product_id, Product.name).filter(
        Product.is_active == True,
        Product.name.ilike(f"%{q}%")
    ).limit(limit).all()
    
    return {
        "query": q,
        "suggestions": [
            {"product_id": p.product_id, "name": p.name}
            for p in products
        ]
    }


