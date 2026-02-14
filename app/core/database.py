from typing import Generator
from datetime import datetime
from decimal import Decimal
import json
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, Session, declarative_base
from app.core.config import settings
import logging

logging.getLogger('sqlalchemy.engine').setLevel(logging.WARNING)


logger = logging.getLogger(__name__)



# Custom JSON encoder (optional - uncomment if needed)
class SQLAlchemyEncoder(json.JSONEncoder):
    """Custom JSON encoder for SQLAlchemy model objects."""
    def default(self, obj):
        if isinstance(obj, datetime):
            return obj.isoformat()
        elif isinstance(obj, Decimal):
            return float(obj)
        elif hasattr(obj, '__dict__'):
            # Serialize SQLAlchemy model
            return {k: v for k, v in obj.__dict__.items() if not k.startswith('_')}
        return super().default(obj)



# Create SQLAlchemy engine
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,  # Avoid stale connections
    echo=False,  # Set to True for SQL query logging
    pool_size=10,
    max_overflow=20,
)



# Create SessionLocal class
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
    expire_on_commit=False
)



# Create Base class for models
Base = declarative_base()



def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db  # Works as a generator
    except Exception as e:
        logger.error(f"Database session error: {e}")
        db.rollback()
        raise
    finally:
        db.close()  # Automatically close when the API route executes



@event.listens_for(engine, "connect")
def set_postgres_pragma(dbapi_conn, connection_record):
    """
    Enable foreign key constraints and set search path.
    
    This event listener runs when a new database connection is established.
    """
    cursor = dbapi_conn.cursor()
    cursor.execute("SET search_path TO public")
    cursor.close()





def create_tables() -> None:
    """
    Create all database tables from models.
    
    This is called during application startup to ensure tables exist.
    """
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables created successfully")
    except Exception as e:
        logger.error(f"Error creating database tables: {e}")
        raise



def seed_scopes(db: Session):
    """Create default scopes."""
    from app.crud import auth as auth_crud
    
    scopes_data = [
        ("read", "Read access to resources"),
        ("write", "Write/Create access to resources"),
        ("delete", "Delete access to resources"),
        ("admin", "Full admin access")
    ]
    
    logger.info("Creating default scopes...")
    for scope_name, description in scopes_data:
        existing = auth_crud.get_scope_by_name(db, scope_name)
        if not existing:
            auth_crud.create_scope(db, scope_name, description)
            logger.info(f"  ✓ Created scope: {scope_name}")
        else:
            logger.info(f"  - Scope already exists: {scope_name}")



def seed_roles(db: Session):
    """Create default roles and assign scopes."""
    from app.crud import auth as auth_crud
    
    roles_data = [
        ("admin", "Administrator with full access"),
        ("customer", "Regular customer")
    ]
    
    logger.info("Creating default roles...")
    for role_name, description in roles_data:
        existing = auth_crud.get_role_by_name(db, role_name)
        if not existing:
            role = auth_crud.create_role(db, role_name, description)
            logger.info(f"  ✓ Created role: {role_name}")
            
            # Assign scopes to roles
            if role_name == "admin":
                # Admin gets all scopes
                scope_names = ["read", "write", "delete", "admin"]
                for scope_name in scope_names:
                    scope = auth_crud.get_scope_by_name(db, scope_name)
                    if scope:
                        auth_crud.assign_scope_to_role(db, role.role_id, scope.scope_id)
                logger.info(f"    ✓ Assigned scopes to admin: {scope_names}")
            
            elif role_name == "customer":
                # Customer gets only read
                scope = auth_crud.get_scope_by_name(db, "read")
                if scope:
                    auth_crud.assign_scope_to_role(db, role.role_id, scope.scope_id)
                logger.info(f"    ✓ Assigned scopes to customer: ['read']")
        else:
            logger.info(f"  - Role already exists: {role_name}")


def create_admin_user(db: Session):
    """Create default admin user if not exists."""
    from app.models.user import User
    from app.models.auth import Role
    from app.core.security import get_password_hash
    
    try:
        logger.info("Creating default admin user...")
        
        admin_email = getattr(settings, 'ADMIN_EMAIL', "admin@grocenow.com")
        admin_password = getattr(settings, 'ADMIN_PASSWORD', "Admin@123")
        
        # Check if admin already exists (safe query - returns None if not found)
        existing_admin = db.query(User).filter(User.email == admin_email).first()
        
        if existing_admin:
            logger.info(f"  - Admin user already exists: {admin_email}")
            return
        
        # Get admin role (use role_name, not name)
        admin_role = db.query(Role).filter(Role.role_name == "admin").first()
        if not admin_role:
            logger.error("  ✗ Admin role not found. Cannot create admin user.")
            return
        
        # Create admin user (removed is_verified field)
        hashed_password = get_password_hash(admin_password)
        admin_user = User(
            email=admin_email,
            password_hash=hashed_password,
            first_name="Admin",
            last_name="User",
            phone_number="+919999999999",
            is_active=True
        )
        
        db.add(admin_user)
        db.commit()
        db.refresh(admin_user)
        
        # Assign admin role to user
        from app.models.auth import UserRole
        user_role = UserRole(
            user_id=admin_user.user_id,
            role_id=admin_role.role_id,
            assigned_by=admin_user.user_id
        )
        db.add(user_role)
        db.commit()
        
        logger.info(f"  ✓ Created admin user: {admin_email}")
        logger.info(f"  ✓ Assigned admin role to user")
        logger.info(f"  ⚠ Default password: {admin_password} (CHANGE THIS IN PRODUCTION!)")
        
    except Exception as e:
        logger.error(f"  ✗ Error creating admin user: {str(e)}")
        db.rollback()



def init_db():
    """
    Initialize database with tables and seed data.
    
    This function:
    1. Creates all database tables
    2. Seeds default scopes (read, write, delete, admin)
    3. Seeds default roles (admin, customer)
    4. Creates default admin user
    
    Can be called manually or on application startup.
    Safe to run multiple times (idempotent).
    
    Usage:
        from app.core.database import init_db
        init_db()
    """
    # Import models to register them with Base
    from app.models import user, auth, product
    
    logger.info("=" * 60)
    logger.info("DATABASE INITIALIZATION")
    logger.info("=" * 60)
    
    # Step 1: Create tables
    logger.info("\n[1/4] Creating database tables...")
    create_tables()
    
    # Step 2-4: Seed data
    db = SessionLocal()
    try:
        logger.info("\n[2/4] Seeding scopes...")
        seed_scopes(db)
        
        logger.info("\n[3/4] Seeding roles...")
        seed_roles(db)
        
        logger.info("\n[4/4] Creating admin user...")
        create_admin_user(db)
        
        logger.info("\n" + "=" * 60)
        logger.info("✓ Database initialized successfully!")
        logger.info("=" * 60)
        
    except Exception as e:
        logger.error(f"\n✗ Error during database initialization: {e}")
        db.rollback()
        raise
    finally:
        db.close()




if __name__ == "__main__":
    """
    Run this script directly to initialize the database:
    
    python -m app.core.database
    """
    init_db()
