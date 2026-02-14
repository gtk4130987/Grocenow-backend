from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from app.core.database import get_db
from app.models.product import Product, Category, ProductVariant
from app.models.order import Order, OrderItem
from app.models.user import User
from typing import Any
from datetime import datetime, timedelta

router = APIRouter()


@router.get("/dashboard-stats")
def get_dashboard_stats(db: Session = Depends(get_db)) -> Any:
    """Get dashboard statistics - PUBLIC"""
    
    # Total users
    total_users = db.query(User).count()
    
    # Orders today
    today = datetime.now().date()
    orders_today = db.query(Order).filter(
        func.date(Order.created_at) == today
    ).count()
    
    # Total products
    total_products = db.query(Product).filter(Product.is_active == True).count()
    
    # Revenue today
    revenue_today = db.query(func.sum(Order.total_amount)).filter(
        func.date(Order.created_at) == today
    ).scalar() or 0
    
    # Weekly sales for chart
    weekly_sales = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        day_revenue = db.query(func.sum(Order.total_amount)).filter(
            func.date(Order.created_at) == day
        ).scalar() or 0
        weekly_sales.append({
            "day": day.strftime("%a"),
            "revenue": float(day_revenue)
        })
    
    return {
        "total_users": total_users,
        "orders_today": orders_today,
        "total_products": total_products,
        "revenue_today": float(revenue_today),
        "weekly_sales": weekly_sales
    }


@router.get("/category-distribution")
def get_category_distribution(db: Session = Depends(get_db)) -> Any:
    """Get product distribution by category - PUBLIC"""
    
    categories = db.query(
        Category.name,
        func.count(Product.product_id).label('count')
    ).join(Product).filter(
        Product.is_active == True
    ).group_by(Category.name).all()
    
    if not categories or len(categories) == 0:
        # Return empty data if no categories
        return {
            "labels": [],
            "data": []
        }
    
    return {
        "labels": [cat.name for cat in categories],
        "data": [cat.count for cat in categories]
    }


@router.get("/monthly-revenue")
def get_monthly_revenue(db: Session = Depends(get_db)) -> Any:
    """Get revenue for last 6 months - PUBLIC"""
    
    revenues = []
    labels = []
    
    for i in range(5, -1, -1):
        # Calculate month
        target_date = datetime.now() - timedelta(days=30*i)
        month_name = target_date.strftime("%b")
        
        # Get revenue for that month
        revenue = db.query(func.sum(Order.total_amount)).filter(
            func.extract('month', Order.created_at) == target_date.month,
            func.extract('year', Order.created_at) == target_date.year
        ).scalar() or 0
        
        labels.append(month_name)
        revenues.append(float(revenue))
    
    return {
        "labels": labels,
        "data": revenues
    }


@router.get("/top-products")
def get_top_products(db: Session = Depends(get_db), limit: int = 5) -> Any:
    """Get top selling products - PUBLIC"""
    
    try:
        # Query to get products with most order items
        top_products = db.query(
            Product.name,
            func.sum(OrderItem.quantity).label('units_sold')
        ).join(ProductVariant, Product.product_id == ProductVariant.product_id)\
         .join(OrderItem, OrderItem.variant_id == ProductVariant.variant_id)\
         .group_by(Product.name)\
         .order_by(desc('units_sold'))\
         .limit(limit).all()
        
        if not top_products or len(top_products) == 0:
            # Fallback: just return random products
            products = db.query(Product).filter(Product.is_active == True).limit(limit).all()
            return {
                "labels": [p.name for p in products],
                "data": [0] * len(products)
            }
        
        return {
            "labels": [p.name for p in top_products],
            "data": [int(p.units_sold) for p in top_products]
        }
    except Exception as e:
        # Return empty data on error
        return {
            "labels": [],
            "data": []
        }


@router.get("/user-activity")
def get_user_activity(db: Session = Depends(get_db)) -> Any:
    """Get user activity by hour - PUBLIC"""
    
    today = datetime.now().date()
    
    activity = []
    labels = []
    
    for hour in range(0, 24, 4):
        label = f"{hour:02d}:00"
        labels.append(label)
        
        # Count orders in that hour
        count = db.query(Order).filter(
            func.date(Order.created_at) == today,
            func.extract('hour', Order.created_at) == hour
        ).count()
        
        activity.append(count)
    
    return {
        "labels": labels,
        "data": activity
    }


@router.get("/recent-orders")
def get_recent_orders(db: Session = Depends(get_db), limit: int = 10) -> Any:
    """Get recent orders - PUBLIC"""
    
    orders = db.query(Order).order_by(desc(Order.created_at)).limit(limit).all()
    
    result = []
    for order in orders:
        user = db.query(User).filter(User.user_id == order.user_id).first()
        
        result.append({
            "order_id": order.order_id,
            "customer_name": f"{user.first_name} {user.last_name}" if user else "Unknown",
            "date": order.created_at.strftime("%Y-%m-%d"),
            "amount": float(order.total_amount),
            "status": order.order_status
        })
    
    return result
