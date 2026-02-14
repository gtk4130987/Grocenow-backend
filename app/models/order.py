from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean, Numeric, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class Order(Base):
    """Orders table."""
    
    __tablename__ = "orders"
    
    order_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    order_number = Column(String(50), unique=True, nullable=False, index=True)
    user_id = Column(
        Integer,
        ForeignKey("users.user_id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    order_status = Column(String(50), default="pending", nullable=False, index=True)
    payment_status = Column(String(50), default="pending", nullable=False)
    sub_total = Column(Numeric(12, 2), nullable=False)
    discount_amount = Column(Numeric(10, 2), default=0)
    delivery_charges = Column(Numeric(10, 2), default=0)
    total_amount = Column(Numeric(12, 2), nullable=False)
    delivery_address_id = Column(Integer, ForeignKey("user_addresses.address_id", ondelete="SET NULL"))
    billing_address_id = Column(Integer, ForeignKey("user_addresses.address_id", ondelete="SET NULL"))
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )
    
    # Relationships
    user = relationship("User", back_populates="orders")
    order_items = relationship(
        "OrderItem",
        back_populates="order",
        cascade="all, delete",
        passive_deletes=True
    )
    payment = relationship(
        "Payment",
        back_populates="order",
        cascade="all, delete",
        passive_deletes=True,
        uselist=False
    )
    invoice = relationship(
        "Invoice",
        back_populates="order",
        cascade="all, delete",
        passive_deletes=True,
        uselist=False
    )


class OrderItem(Base):
    """Order items table."""
    
    __tablename__ = "order_items"
    
    order_item_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    order_id = Column(
        Integer,
        ForeignKey("orders.order_id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    variant_id = Column(
        Integer,
        ForeignKey("product_variants.variant_id", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )
    quantity = Column(Integer, nullable=False)
    unit_price = Column(Numeric(10, 2), nullable=False)
    total_price = Column(Numeric(12, 2), nullable=False)
    hsn_code = Column(String(20))
    gst_rate = Column(Numeric(5, 2), default=0)
    gst_amount = Column(Numeric(10, 2), default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    # Relationships
    order = relationship("Order", back_populates="order_items")


class Payment(Base):
    """Payments table."""
    
    __tablename__ = "payments"
    
    payment_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    order_id = Column(
        Integer,
        ForeignKey("orders.order_id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True
    )
    payment_method = Column(String(50), nullable=False)
    gateway = Column(String(50))
    gateway_transaction_id = Column(String(255), unique=True, index=True)
    amount = Column(Numeric(12, 2), nullable=False)
    payment_status = Column(String(50), default="pending", nullable=False, index=True)
    failure_reason = Column(Text)
    processed_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )
    
    # Relationships
    order = relationship("Order", back_populates="payment")


class Invoice(Base):
    """Invoices table."""
    
    __tablename__ = "invoices"
    
    invoice_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    order_id = Column(
        Integer,
        ForeignKey("orders.order_id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True
    )
    invoice_number = Column(String(50), unique=True, nullable=False, index=True)
    invoice_date = Column(DateTime(timezone=True), server_default=func.now())
    sub_total = Column(Numeric(12, 2), nullable=False)
    total_tax = Column(Numeric(10, 2), default=0)
    total_amount = Column(Numeric(12, 2), nullable=False)
    invoice_status = Column(String(50), default="generated")
    pdf_url = Column(String(500))
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )
    
    # Relationships
    order = relationship("Order", back_populates="invoice")
