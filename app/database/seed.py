"""
Seed database with sample products, categories, subcategories, and brands.
Run this script once to populate the database.
"""

import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from app.models.user import User, UserAddress
from app.models.auth import Role, Scope, UserRole, RoleScope, RevokedToken, RefreshTokenFamily
from app.models.product import Category, SubCategory, Brand, Product, ProductVariant, ProductImage
from app.models.cart import CartGroup, CartItem
from app.models.wishlist import WishlistGroup, WishlistItem
from app.models.order import Order, OrderItem, Payment, Invoice

from app.core.database import SessionLocal
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

db = SessionLocal()

try:
    # ════════════════════════════════════════════════════════════════════════
    # 1. CREATE 10 CATEGORIES
    # ════════════════════════════════════════════════════════════════════════
    
    categories_data = [
        {"name": "Vegetables", "description": "Fresh organic vegetables"},
        {"name": "Fruits", "description": "Fresh seasonal fruits"},
        {"name": "Dairy & Eggs", "description": "Milk, yogurt, cheese, eggs"},
        {"name": "Grains & Cereals", "description": "Rice, flour, oats, pasta"},
        {"name": "Spices & Condiments", "description": "Spices, oils, sauces"},
        {"name": "Proteins", "description": "Meat, fish, legumes"},
        {"name": "Bakery & Bread", "description": "Bread, cakes, pastries"},
        {"name": "Beverages", "description": "Drinks, juices, tea, coffee"},
        {"name": "Snacks", "description": "Chips, cookies, nuts"},
        {"name": "Frozen Foods", "description": "Frozen vegetables, ice cream"},
    ]
    
    categories = []
    for cat_data in categories_data:
        existing = db.query(Category).filter(Category.name == cat_data["name"]).first()
        if not existing:
            category = Category(**cat_data, is_active=True)
            db.add(category)
            db.commit()
            db.refresh(category)
            categories.append(category)
            logger.info(f"✅ Created category: {category.name}")
        else:
            categories.append(existing)
            logger.info(f"⏭️  Category exists: {existing.name}")
    
    # ════════════════════════════════════════════════════════════════════════
    # 2. CREATE 10 SUBCATEGORIES (1 per category with HSN codes)
    # ════════════════════════════════════════════════════════════════════════
    
    subcategories_data = [
        {"category_id": categories[0].category_id, "name": "Leafy Greens", "description": "Spinach, lettuce, kale", "hsn_code": "0709"},
        {"category_id": categories[1].category_id, "name": "Citrus Fruits", "description": "Orange, lemon, lime", "hsn_code": "0805"},
        {"category_id": categories[2].category_id, "name": "Milk Products", "description": "Milk, yogurt, cheese", "hsn_code": "0401"},
        {"category_id": categories[3].category_id, "name": "Rice Varieties", "description": "Basmati, jasmine, brown rice", "hsn_code": "1006"},
        {"category_id": categories[4].category_id, "name": "Cooking Oils", "description": "Olive oil, coconut oil, mustard oil", "hsn_code": "1509"},
        {"category_id": categories[5].category_id, "name": "Legumes", "description": "Lentils, beans, chickpeas", "hsn_code": "0713"},
        {"category_id": categories[6].category_id, "name": "Fresh Bread", "description": "Whole wheat, white bread", "hsn_code": "1905"},
        {"category_id": categories[7].category_id, "name": "Hot Beverages", "description": "Tea, coffee", "hsn_code": "0901"},
        {"category_id": categories[8].category_id, "name": "Chips & Crackers", "description": "Potato chips, crackers", "hsn_code": "1905"},
        {"category_id": categories[9].category_id, "name": "Frozen Vegetables", "description": "Mixed vegetables, peas", "hsn_code": "0710"},
    ]
    
    subcategories = []
    for subcat_data in subcategories_data:
        existing = db.query(SubCategory).filter(
            SubCategory.name == subcat_data["name"],
            SubCategory.category_id == subcat_data["category_id"]
        ).first()
        if not existing:
            subcategory = SubCategory(**subcat_data, is_active=True)
            db.add(subcategory)
            db.commit()
            db.refresh(subcategory)
            subcategories.append(subcategory)
            logger.info(f"✅ Created subcategory: {subcategory.name} (HSN: {subcategory.hsn_code})")
        else:
            subcategories.append(existing)
            logger.info(f"⏭️  Subcategory exists: {existing.name}")
    
    # ════════════════════════════════════════════════════════════════════════
    # 3. CREATE 10 BRANDS (with website URLs)
    # ════════════════════════════════════════════════════════════════════════
    
    brands_data = [
        {"name": "Fresh Farms", "description": "Organic farm products", "website_url": "https://freshfarms.in"},
        {"name": "Pure Organic", "description": "100% organic certified", "website_url": "https://pureorganic.in"},
        {"name": "Daily Fresh", "description": "Freshly sourced daily", "website_url": "https://dailyfresh.in"},
        {"name": "Green Valley", "description": "Local valley produce", "website_url": "https://greenvalley.in"},
        {"name": "Nature's Best", "description": "Natural products", "website_url": "https://naturesbest.in"},
        {"name": "Heritage Foods", "description": "Traditional recipes", "website_url": "https://heritagefoods.in"},
        {"name": "Premium Select", "description": "Premium quality selection", "website_url": "https://premiumselect.in"},
        {"name": "Local Harvest", "description": "Local farmers collective", "website_url": "https://localharvest.in"},
        {"name": "Supreme Quality", "description": "Top quality guarantee", "website_url": "https://supremequality.in"},
        {"name": "Eco Pure", "description": "Eco-friendly products", "website_url": "https://ecopure.in"},
    ]
    
    brands = []
    for brand_data in brands_data:
        existing = db.query(Brand).filter(Brand.name == brand_data["name"]).first()
        if not existing:
            brand = Brand(**brand_data, is_active=True)
            db.add(brand)
            db.commit()
            db.refresh(brand)
            brands.append(brand)
            logger.info(f"✅ Created brand: {brand.name}")
        else:
            brands.append(existing)
            logger.info(f"⏭️  Brand exists: {existing.name}")
    
    # ════════════════════════════════════════════════════════════════════════
    # 4. CREATE 10 PRODUCTS (1 per category, each with 2 variants + HSN + Barcode)
    # ════════════════════════════════════════════════════════════════════════
    
    products_data = [
        {
            "name": "Tomato",
            "description": "Fresh red tomatoes, locally sourced",
            "category_idx": 0,
            "hsn_code": "07020000",
            "gst_rate": 0,
            "variants": [
                ("500g", 50, 45, "8901234500001"),
                ("1kg", 90, 80, "8901234500002")
            ]
        },
        {
            "name": "Apple",
            "description": "Red delicious apples, crispy and sweet",
            "category_idx": 1,
            "hsn_code": "08081000",
            "gst_rate": 0,
            "variants": [
                ("500g", 120, 100, "8901234510001"),
                ("1kg", 220, 190, "8901234510002")
            ]
        },
        {
            "name": "Milk",
            "description": "Fresh whole milk, pasteurized",
            "category_idx": 2,
            "hsn_code": "04011000",
            "gst_rate": 0,
            "variants": [
                ("500ml", 50, 45, "8901234520001"),
                ("1L", 90, 80, "8901234520002")
            ]
        },
        {
            "name": "Basmati Rice",
            "description": "Premium aged basmati rice",
            "category_idx": 3,
            "hsn_code": "10063000",
            "gst_rate": 5,
            "variants": [
                ("1kg", 250, 220, "8901234530001"),
                ("5kg", 1200, 1050, "8901234530002")
            ]
        },
        {
            "name": "Olive Oil",
            "description": "Extra virgin olive oil, cold pressed",
            "category_idx": 4,
            "hsn_code": "15099000",
            "gst_rate": 12,
            "variants": [
                ("500ml", 400, 350, "8901234540001"),
                ("1L", 750, 650, "8901234540002")
            ]
        },
        {
            "name": "Chicken Breast",
            "description": "Fresh chicken breast, antibiotic free",
            "category_idx": 5,
            "hsn_code": "02071400",
            "gst_rate": 0,
            "variants": [
                ("500g", 400, 350, "8901234550001"),
                ("1kg", 750, 650, "8901234550002")
            ]
        },
        {
            "name": "Whole Wheat Bread",
            "description": "Fresh whole wheat bread, no preservatives",
            "category_idx": 6,
            "hsn_code": "19051000",
            "gst_rate": 0,
            "variants": [
                ("400g", 60, 50, "8901234560001"),
                ("800g", 110, 95, "8901234560002")
            ]
        },
        {
            "name": "Coffee Powder",
            "description": "Premium ground coffee, arabica beans",
            "category_idx": 7,
            "hsn_code": "09012100",
            "gst_rate": 5,
            "variants": [
                ("200g", 300, 270, "8901234570001"),
                ("500g", 700, 630, "8901234570002")
            ]
        },
        {
            "name": "Potato Chips",
            "description": "Crispy potato chips, lightly salted",
            "category_idx": 8,
            "hsn_code": "20052000",
            "gst_rate": 12,
            "variants": [
                ("100g", 80, 70, "8901234580001"),
                ("200g", 150, 130, "8901234580002")
            ]
        },
        {
            "name": "Frozen Peas",
            "description": "Quick frozen green peas, farm fresh",
            "category_idx": 9,
            "hsn_code": "07104000",
            "gst_rate": 12,
            "variants": [
                ("500g", 150, 130, "8901234590001"),
                ("1kg", 280, 250, "8901234590002")
            ]
        },
    ]
    
    product_count = 0
    variant_count = 0
    
    for prod_data in products_data:
        category = categories[prod_data["category_idx"]]
        brand = brands[prod_data["category_idx"]]
        subcategory = subcategories[prod_data["category_idx"]]
        
        existing = db.query(Product).filter(
            Product.name == prod_data["name"],
            Product.category_id == category.category_id
        ).first()
        
        if not existing:
            product = Product(
                name=prod_data["name"],
                description=prod_data["description"],
                category_id=category.category_id,
                subcategory_id=subcategory.subcategory_id,
                brand_id=brand.brand_id,
                is_active=True
            )
            db.add(product)
            db.commit()
            db.refresh(product)
            product_count += 1
            logger.info(f"✅ Created product: {product.name} in {category.name}")
            
            # Create 2 variants for each product
            for idx, (variant_name, price, cost_price, barcode) in enumerate(prod_data["variants"]):
                variant = ProductVariant(
                    product_id=product.product_id,
                    variant_name=f"{prod_data['name']} - {variant_name}",
                    price=price,
                    cost_price=cost_price,
                    quantity=100,
                    barcode=barcode,
                    hsn_code=prod_data["hsn_code"],
                    gst_rate=prod_data["gst_rate"],
                    is_default=(idx == 0),  # First variant is default
                    is_active=True
                )
                db.add(variant)
                db.commit()
                variant_count += 1
                logger.info(f"  ✅ Created variant: {variant.variant_name} - ₹{price} (HSN: {variant.hsn_code}, GST: {variant.gst_rate}%, Barcode: {barcode})")
        else:
            logger.info(f"⏭️  Product exists: {existing.name}")
    
    logger.info("\n" + "=" * 80)
    logger.info(f"✅ DATABASE SEEDING COMPLETE!")
    logger.info("=" * 80)
    logger.info(f"✓ Categories: {len(categories)}")
    logger.info(f"✓ Subcategories: {len(subcategories)}")
    logger.info(f"✓ Brands: {len(brands)}")
    logger.info(f"✓ Products created: {product_count}")
    logger.info(f"✓ Variants created: {variant_count}")
    logger.info("=" * 80 + "\n")

except Exception as e:
    logger.error(f"❌ Error during seeding: {e}", exc_info=True)
    db.rollback()
finally:
    db.close()
