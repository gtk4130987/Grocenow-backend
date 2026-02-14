# Authentication & Role Documentation

**Project:** GroceNow Grocery E-Commerce Platform  
**Version:** v1.0  
**Last Updated:** 14-Nov-2025  

---

## Overview

This document outlines the authentication system and role-based access control (RBAC) for GroceNow's backend. The system handles user login, token management, and permissions with two defined user roles: Admin and Customer.

---

## Authentication Flow

| Step | Description |
|-------|-------------|
| 1. Register | Users register with email and password. Default role: Customer. |
| 2. Login | System verifies credentials and issues Access and Refresh JWT tokens. |
| 3. Access Token | Short-lived JWT (10 minutes) used for authenticating API requests. |
| 4. Refresh Token | Long-lived JWT (7 days) used to renew Access tokens. |
| 5. Token Revocation | Logout revokes Refresh tokens to prevent reuse. |
| 6. Protected Endpoints | Validate JWT tokens and authorize users based on role for restricted resources. |

### JWT Token Example

"sub": "user@example.com",
"role": "admin",
"iat": 1730000000,
"exp": 1730000300


---

## Authentication Endpoints

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| POST | `/api/v1/auth/signup` | User registration (Customers only) | No |
| POST | `/api/v1/auth/login` | User login and token issue | No |
| POST | `/api/v1/auth/refresh` | Refresh Access token | Yes |
| POST | `/api/v1/auth/logout` | Logout and revoke token | Yes |

---

## Role-Based Access Control (RBAC)

### Roles

| Role | Description | Key Permissions |
|-------|-------------|-----------------|
| Admin | Full system control, manage users, products, orders, and reports. | Create/update/delete users and resources, view analytics. |
| Customer | Typical shopper, manage own profile, browse products and orders. | Browse products, create orders, manage personal data. |

### Permissions Matrix

| Resource | Action | Admin | Customer |
|----------|--------|-------|----------|
| User | Create | ✅ | ❌ |
| User | Read | ✅ | ✅ (self only) |
| User | Update | ✅ | ✅ (self only) |
| User | Delete | ✅ | ❌ |
| Product | Create | ✅ | ❌ |
| Product | Read | ✅ | ✅ |
| Product | Update | ✅ | ❌ |
| Product | Delete | ✅ | ❌ |
| Order | Create | ✅ | ✅ |
| Order | Read | ✅ | ✅ (self only) |
| Order | Update | ✅ | ❌ |
| Order | Delete | ✅ | ❌ |

---

## Token Validation

Routes use FastAPI dependencies to validate tokens and enforce role-based permissions.

Example role-based dependency:

from fastapi import Depends, HTTPException
from auth.dependencies import get_current_user

def role_required(required_role: str):
def wrapper(current_user: User = Depends(get_current_user)):
if current_user.role != required_role:
raise HTTPException(status_code=403, detail="Permission denied")
return current_user
return wrapper

@router.post("/admin-only", dependencies=[Depends(scope_required("admin"))])
async def admin_endpoint():
return {"msg": "Accessible only to admins"}


- Store JWTs securely (HTTP-only cookies preferred).  
- Attach Access tokens in `Authorization: Bearer <token>` header.  

---

## Token Expiry Policy

| Token Type | Lifetime | Storage | Rotation |
|------------|----------|---------|----------|
| Access Token | 10 minutes | Header | Auto refresh via Refresh token |
| Refresh Token | 7 days | DB | Revoked on logout or expiry |

---

## Example Token Flow

1. User logs in, receives Access and Refresh tokens.  
2. Use Access token for API calls.  
3. On Access token expiry, use Refresh token to get a new Access token.  
4. On logout, invalidate Refresh token to block further refreshes.

---