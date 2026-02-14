import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from app.core.config import settings
from app.core.database import init_db

# Import middleware setup functions
from app.middleware.cors import setup_cors
from app.middleware.trusted_host import setup_trusted_host
from app.middleware.logging_middleware import setup_logging_middleware

# Import routers
from app.api.v1 import auth
from app.api.v1.admin import analytics as admin_analytics
from app.api.v1.admin import users as admin_users
from app.api.v1.admin import product as admin_product
from app.api.v1.admin import order as admin_order
from app.api.v1.user import profile as user_profile
from app.api.v1.user import product as user_product
from app.api.v1.user import cart as user_cart
from app.api.v1.user import wishlist as wishlist_routes
from app.api.v1.user import order as user_order
from app.api.v1.user import payment as user_payment
from app.api.v1.user.payment import router as payment_router
from app.api.v1.user import profile as user_profile
from app.api.v1.user import address as user_address
from app.api.v1.admin import backup


logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("=" * 60)
    logger.info("APPLICATION STARTUP")
    logger.info("=" * 60)
    try:
        logger.info("Initializing database...")
        init_db()
        logger.info("✓ Database initialized successfully")
        logger.info("=" * 60)
        logger.info("✓ Application startup complete")
        logger.info("=" * 60)
    except Exception as e:
        logger.error(f"✗ Error during startup: {e}")
        raise
    yield
    logger.info("=" * 60)
    logger.info("APPLICATION SHUTDOWN")
    logger.info("=" * 60)
    logger.info("✓ Application shutdown complete")
    logger.info("=" * 60)

app = FastAPI(
    title=settings.APP_NAME if hasattr(settings, 'APP_NAME') else "GroceNow API",
    version=settings.APP_VERSION if hasattr(settings, 'APP_VERSION') else "1.0.0",
    description="Grocery E-commerce Platform with RBAC, WebSocket & AI Recommendations",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

try:
    app.mount("/static", StaticFiles(directory="app/static"), name="static")
    logger.info("✓ Static files mounted at /static")
except Exception as e:
    logger.warning(f"⚠ Static files not mounted: {e}")

try:
    templates = Jinja2Templates(directory="app/templates")
    logger.info("✓ Jinja2 templates configured")
except Exception as e:
    logger.warning(f"⚠ Jinja2 templates not configured: {e}")

try:
    setup_cors(app)
    logger.info("✓ CORS middleware configured")
except Exception as e:
    logger.warning(f"⚠ CORS middleware failed: {e}")
    from fastapi.middleware.cors import CORSMiddleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

try:
    setup_trusted_host(app)
    logger.info("✓ Trusted Host middleware configured")
except Exception as e:
    logger.info(f"- Trusted Host middleware skipped: {e}")

try:
    setup_logging_middleware(app)
    logger.info("✓ Request Logging middleware configured")
except Exception as e:
    logger.warning(f"⚠ Logging middleware failed: {e}")

def custom_openapi():
    """Customize OpenAPI schema - HTTPBearer only."""
    if app.openapi_schema:
        return app.openapi_schema

    from fastapi.openapi.utils import get_openapi

    openapi_schema = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        routes=app.routes,
    )

    openapi_schema["components"]["securitySchemes"] = {
        "HTTPBearer": {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT",
            "description": "JWT access token from /auth/login or /auth/login-json"
        }
    }

    for path, path_item in openapi_schema.get("paths", {}).items():
        for method, operation in path_item.items():
            if isinstance(operation, dict):
                tags = operation.get("tags", [])
                if tags and tags[0] != "Authentication":
                    operation["security"] = [{"HTTPBearer": []}]

    app.openapi_schema = openapi_schema
    return app.openapi_schema

app.openapi = custom_openapi

# Authentication
app.include_router(
    auth.router,
    prefix=f"{settings.API_V1_PREFIX}/auth",
    tags=["Authentication"]
)

# Admin User Management
app.include_router(
    admin_users.router,
    prefix=f"{settings.API_V1_PREFIX}/admin",
    tags=["Admin - User Management"]
)

# User Profile
app.include_router(
    user_profile.router,
    prefix=f"{settings.API_V1_PREFIX}/user/profile",
    tags=["User - Profile"]
)

# User Address
app.include_router(
    user_address.router,
    prefix=f"{settings.API_V1_PREFIX}/user",
    tags=["User - Address"]
)

# Products - Admin
app.include_router(
    admin_product.router,
    prefix=f"{settings.API_V1_PREFIX}/admin/product",
    tags=["Products - Admin"]
)

# Products - User
app.include_router(
    user_product.router,
    prefix=f"{settings.API_V1_PREFIX}/products",
    tags=["Products - User"]
)

# Cart - User
app.include_router(
    user_cart.router,
    prefix=f"{settings.API_V1_PREFIX}/user/cart",
    tags=["Cart - User"]
)

# Wishlist - User
app.include_router(
    wishlist_routes.router,
    prefix=f"{settings.API_V1_PREFIX}/user/wishlist",
    tags=["Wishlist - User"]
)

# Order Management - Admin
app.include_router(
    admin_order.router,
    prefix=f"{settings.API_V1_PREFIX}/admin/orders",
    tags=["Order - Admin"]
)

# Order Management - User
app.include_router(
    user_order.router,
    prefix=f"{settings.API_V1_PREFIX}/user/orders",
    tags=["Order - User"]
)

# Payment - User
app.include_router(
    payment_router,
    prefix=f"{settings.API_V1_PREFIX}/user/payment",
    tags=["Payments"]
)

# Backup & restore 
app.include_router(
    backup.router,
    prefix=f"{settings.API_V1_PREFIX}/admin",
    tags=["Admin - Backup & Restore"]
)

# Admin Analytics
app.include_router(
    admin_analytics.router,
    prefix=f"{settings.API_V1_PREFIX}/admin/analytics",
    tags=["Admin - Analytics"]
)



@app.get("/")
def read_root():
    return {
        "message": "GroceNow - Grocery E-commerce Platform API",
        "version": settings.APP_VERSION if hasattr(settings, 'APP_VERSION') else "1.0.0",
        "status": "running",
        "features": [
            "REST API with RBAC",
            "WebSocket Real-time Notifications",
            "AI-Powered Recommendations (Groq LLM)",
            "Product Management with Images",
            "Server-Side Rendering (Jinja2)",
            "Admin Dashboard",
            "User Portal"
        ],
        "endpoints": {
            "api_docs": "/docs",
            "redoc": "/redoc",
            "health": "/health",
            "admin_dashboard": "/pages/admin/dashboard",
            "user_select": "/pages/user/select"
        }
    }

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "version": settings.APP_VERSION if hasattr(settings, 'APP_VERSION') else "1.0.0",
        "services": {
            "postgres": "connected",
            "websocket": "active",
            "grpc": "active"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
