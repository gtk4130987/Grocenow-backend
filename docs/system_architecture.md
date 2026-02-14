# System Architecture Document
**GroceNow - Grocery E-commerce Platform**  
Version: 1.0  
Last Updated: 14 November 2025  
Technology Stack: FastAPI + PostgreSQL

---

## 1. Executive Summary

GroceNow is a modern grocery e-commerce platform built with FastAPI and PostgreSQL. The system provides comprehensive online grocery shopping with and role-based access control for administrators and customers.

### 1.1 Purpose

- Centralized management of grocery products and orders
- Secure payment processing and transaction management
- Role-based access for Admin and Customer roles

### 1.2 Key Features

- JWT-based authentication with role-based access control (RBAC)
- Product catalog with image upload and management
- Shopping cart and wishlist functionality
- Order management with real-time status updates
- Payment gateway integration
- Admin analytics and reporting dashboard
- Multi-address management for delivery
- Database backup and restore capabilities

---

## 2. Technology Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Backend Framework** | FastAPI | RESTful API, WebSocket support, async operations |
| **Database** | PostgreSQL | Primary relational data store |
| **ORM** | SQLAlchemy | Database models and queries |
| **Authentication** | JWT (JSON Web Tokens) | Secure token-based authentication |
| **Password Hashing** | argon2 | Secure password storage |
| **File Storage** | Local File System | Product images, profile pictures |
| **Mongo Db** | For logging middleware |

---

## 3. High-Level Architecture

┌─────────────────────────────────────────────────────────────┐
│                        Client Layer                         │
│    (Web Browser, Admin Dashboard, User Portal, Mobile)      │
└────────────────────────┬────────────────────────────────────┘
                         │ HTTPS/REST 
                         │
                         │
┌────────────────────────▼────────────────────────────────────┐
│                   FastAPI Application                        │
│  ┌──────────────────────────────────────────────────────┐  │
│  │              Middleware Stack                         │  │
│  │  -  CORS Middleware (Cross-Origin Requests)           │  │
│  │  -  Trusted Host Middleware (Security)                │  │
│  │  -  Logging Middleware                                │  │
│  │  -  JWT Authentication dependency                     │  │
│  └──────────────────────┬───────────────────────────────┘  │
│                         │                                    │
│  ┌──────────────────────▼───────────────────────────────┐  │
│  │              API Router Layer (v1)                    │  │
│  │  /auth           -  Login, Register, Refresh          │  │
│  │  /user/profile   -  Profile, Address Management       │  │
│  │  /products       -  Catalog, Search, Filter           │  │
│  │  /user/cart      -  Add, Update, Remove Items         │  │
│  │  /user/wishlist  -  Wishlist Operations               │  │
│  │  /user/orders    -  Place Order, Order History        │  │
│  │  /user/payment   -  Payment Processing                   │  │
│  │  /admin/*        -  Admin Operations                  │  │
│  └──────────────────────┬───────────────────────────────┘  │
│                         │                                    │
│  ┌──────────────────────▼───────────────────────────────┐  │
│  │            Business Logic Layer                       │  │
│  │  -  Order Processing & Validation                     │  │
│  │  -  Payment                                           │  │
│  │  -  Price Calculation                                 │  │
│  │  -  Analytics & Reporting                             │  │
│  │  -  Backup & Restore Operations                       │  │
│  └──────────────────────┬───────────────────────────────┘  │
│                         │                                    │
│  ┌──────────────────────▼───────────────────────────────┐  │
│  │          Data Access Layer                           │  │
│  │         SQLAlchemy ORM Models                         │  │
│  │  -  User  -  Product  -  Order  -  Payment               │  │
│  │  -  Cart  -  Address                                 │  │
│  └──────────────────────┬───────────────────────────────┘  │
└─────────────────────────┼───────────────────────────────────┘
                          │
                ┌─────────┴─────────┐
                │                   │
      ┌─────────▼────────┐  ┌──────▼──────────────┐
      │   PostgreSQL     │  │   github Storage      │
      │  (Primary DB)    │  │  /static/uploads/   │
      │  -  Users         │  │  -  Product Images   │
      │  -  Products      │  │  -  Profile Pics     │
      │  -  Orders        │  └─────────────────────┘
      │  -  Payments      │
      │  -  Cart          │
      │  -  Addresses     │
      └──────────────────┘
      

## 4. Data Flow Diagrams

### 4.1 User Registration & Login Flow

Customer → POST /auth/register  
  ↓  
Validate Input (Pydantic Schema)  
  ↓  
Check Email Uniqueness → PostgreSQL  
  ↓  
Hash Password (bcrypt)  
  ↓  
Create User Record → PostgreSQL  
  ↓  
Generate JWT Tokens (Access + Refresh)  
  ↓  
Return Tokens to Client  

---

### 4.2 Product Browsing & Adding to Cart

Customer → GET /products?category=dairy  
  ↓  
Auth Middleware (Verify JWT)  
  ↓  
Query PostgreSQL (Products Table)  
  ↓  
Return Product List  

Customer → POST /user/cart (Add to Cart)  
  ↓  
Auth Middleware  
  ↓  
Validate Product ID & Stock → PostgreSQL  
  ↓  
Check Existing Cart Item  
  ↓  
Insert/Update Cart Table → PostgreSQL  
  ↓  
Return Updated Cart  

---

### 4.3 Order Placement & Payment Flow

Customer → POST /user/orders (Place Order)  
  ↓  
Auth Middleware (Verify JWT)  
  ↓  
Fetch Cart Items → PostgreSQL  
  ↓  
Validate Stock Availability  
  ↓  
Calculate Total (Price + Tax - Discount)  
  ↓  
BEGIN TRANSACTION  
  ↓  
Create Order Record → Orders Table  
  ↓  
Create Order Items → Order_Items Table  
  ↓  
Reduce Product Stock → Products Table  
  ↓  
Clear Cart → Cart Table  
  ↓  
COMMIT TRANSACTION  
  ↓  
Return Order ID  

Customer → POST /user/payment/initiate  
  ↓  
Validate Order ID → PostgreSQL  
  ↓  
Call Payment Gateway API  
  ↓  
Store Payment Record → Payments Table  
  ↓  
Return Payment URL/Token   

---

### 4.6 Admin Product Upload Flow

Admin → POST /admin/product (Form with Image)  
  ↓  
Auth Middleware (Verify Role = Admin)  
  ↓  
Validate Form Data (Pydantic)  
  ↓  
Validate Image File (Type, Size)  
  ↓  
Generate Unique Filename  
  ↓  
Save Image → /static/uploads/products/   github
  ↓  
Create Product Record → PostgreSQL (with image_url)  
  ↓  
Return Product Details  

---

### 4.7 Database Backup Flow

Admin → POST /admin/backup/full  
  ↓  
Auth Middleware (Verify Role = Admin)  
  ↓  
Generate Backup Filename (timestamp)  
  ↓  
Execute pg_dump Command  
  ↓  
Compress Backup File (.sql.gz)  
  ↓  
Upload to GitHub Repository  
  ↓  
Store Backup Metadata → Backups Table  
  ↓  
Return Backup Details  

Admin → POST /admin/backup/restore  
  ↓  
Verify Backup File Exists  
  ↓  
Download from GitHub  
  ↓  
Validate Backup Integrity  
  ↓  
Execute pg_restore Command  
  ↓  
Log Restore Operation  
  ↓  
Return Success/Failure  

---

### 5 Middleware Stack

#### CORS Middleware
- Cross-origin resource sharing configuration
- Allowed origins configuration

#### Trusted Host
- Trusted host for domain restriction 

#### Logging Middleware
- Request/response logging
- Audit trail creation
- Performance monitoring
- Error tracking

---


## 6. Contact & Support

**Developer:** Thirukumaran G
**Documentation:** /docs  
**Support Email:** gthirukumaran96776@gmail.com





