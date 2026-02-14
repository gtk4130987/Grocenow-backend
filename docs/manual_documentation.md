Grocery E-commerce Platform – API Documentation
Version: 1.0.0
Base URL: https://api.grocenow.in/api/v1/
Framework: FastAPI
Last Updated: 12 Nov 2025
Authentication: JWT Bearer Token (Authorization: Bearer <access_token>)
Content Type: application/json

Overview
The Grocery E-commerce Platform is a backend system built using FastAPI. It supports customer account management, product management, order processing, and payment authentication. The application enables seamless, role-based operations for Admin and Customer users.

Roles & Permissions
Role	Capabilities
Admin	Manage products (create, update, delete), view orders, manage customers
Customer	Browse products, manage cart, place orders, make payments, view order history


1. Authentication

## Authentication Endpoints

### 1️⃣ User Signup

| Method | Endpoint | Auth | Description |
|--------|-----------|------|-------------|
| POST | `/auth/signup` | ❌ No | Register a new user (Customer account creation with profile image upload) |

**Request Body (multipart/form-data):**

| Field | Type | Required | Description |
|-------|------|-----------|-------------|
| email | string | Yes | User email address |
| password | string | Yes | Must be at least 8 characters long |
| first_name | string | Yes | First name of the user |
| last_name | string | Yes | Last name of the user |
| phone_number | string | No | Optional user phone number (10–20 digits) |
| profile_image | file | No | Optional profile picture upload (image/jpeg or image/png) |

**Sample Request (Form Data):**
email=gtk@grocenow.com
password=Password@123
first_name=Thirukumaran
last_name=G
phone_number=9677648663
profile_image=@/path/to/image.jpg


**Sample Response (201 Created):**
{
"user_id": 2,
"email": "gtk@grocenow.com",
"first_name": "Thirukumaran",
"last_name": "G",
"phone_number": "9677648663",
"profile_image": "https://raw.githubusercontent.com/gtk4130987/grocenow/main/products/images/users/users_2_904f43cd.jpg",
"is_active": true,
"last_login": null,
"created_at": "2025-11-12T02:49:47.214840+05:30",
"updated_at": "2025-11-12T02:49:47.427449+05:30"
}

### 2️⃣ Forgot Password (Send OTP)

| Method | Endpoint | Auth | Description |
|--------|-----------|------|-------------|
| POST | `/auth/forget-password` | ❌ No | Send a 6-digit OTP to the registered email address for password reset |

**Request Body (multipart/form-data):**

| Field | Type | Required | Description |
|-------|------|-----------|-------------|
| email | string | Yes | Registered email address |

**Sample Request (Form Data):**
email=thirukumaran.g2022ai-ds@sece.ac.in

**Sample Response (200 OK):**
{
"message": "OTP sent successfully",
"detail": "Check your email for the 6-digit OTP code. Valid for 2 minutes.",
"email": "thirukumaran.g2022ai-ds@sece.ac.in"
}

### 3️⃣ Reset Password (Using OTP)

| Method | Endpoint | Auth | Description |
|--------|-----------|------|-------------|
| POST | `/auth/reset-password` | ❌ No | Reset account password using a valid 6-digit OTP sent to the user's email |

**Request Body (multipart/form-data):**

| Field | Type | Required | Description |
|-------|------|-----------|-------------|
| email | string | Yes | Registered email address |
| otp | string | Yes | 6-digit OTP received in email |
| new_password | string | Yes | New password (minimum 8 characters) |
| confirm_password | string | Yes | Confirm new password (must match the new password) |

**Sample Request (Form Data):**
email=thirukumaran.g2022ai-ds@sece.ac.in
otp=837571
new_password=NewPassword@123
confirm_password=NewPassword@123

**Sample Response (200 OK):**

{
"message": "Password reset successfully",
"detail": "Please login with your new password. All existing sessions have been logged out."
}


### 4️⃣ User Login

| Method | Endpoint | Auth | Description |
|--------|-----------|------|-------------|
| POST | `/auth/login` | ❌ No | Authenticate user and issue JWT access token |

**Request Body (multipart/form-data):**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| email | string | Yes | User email address |
| password | string | Yes | User password |

**Sample Request (Form Data):**
email=thirukumaran.g2022ai-ds@sece.ac.in
password=Password@123

**Sample Response (200 OK):**
{
"access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ0aGlydWt1bWFyYW4uZzIwMjJhaS1kc0BzZWNlLmFjLmluIiwidXNlcl9pZCI6Mywic2NvcGVzIjpbInJlYWQiXSwiZXhwIjoxNzYyOTAwNTI4LCJpYXQiOjE3NjI4OTY5MjgsInR5cGUiOiJhY2Nlc3MiLCJqdGkiOiJwdENOOGkzeW8xcEw0LUw3T1ZHVkh2b3FrLWVpaXpWYXNSMDBwcVZzRXVrIn0.QVL9iwqifk3aLOHgfOtm_w7QXgwO7oSxWTbLcPm4RGI",
"token_type": "bearer",
"expires_in": 3600
}

### 5️⃣ Refresh Token

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/auth/refresh` | ✅ Yes (Refresh Token in Cookie) | Generate new access token using a valid refresh token stored in HTTP-only cookie |

**Request Body:**

_No request body; refresh token is sent automatically as a secure HTTP-only cookie._

**Sample Response (200 OK):**
{
"access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ0aGlydWt1bWFyYW4uZzIwMjJhaS1kc0BzZWNlLmFjLmluIiwidXNlcl9pZCI6Mywic2NvcGVzIjpbInJlYWQiXSwiZXhwIjoxNzYyOTAwNTkwLCJpYXQiOjE3NjI4OTY5OTAsInR5cGUiOiJhY2Nlc3MiLCJqdGkiOiJqejFNUU0zZkJTV1BiVW5wRV9pcmhuU0NfMUNTZVQ3QnBuZ3prV0d4ZWlVIn0.QuMle2K6j9wAjAkyvVlo8jF6MSzjNiN0rUPtLdVg33c",
"token_type": "bearer",
"expires_in": 3600
}


### 6️⃣ Logout

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/auth/logout` | ✅ Yes (Access Token) | Logout user by revoking access and refresh tokens (single device logout) |

**Request Body:**

_No request body; access token must be included in Authorization header, refresh token sent as HTTP-only cookie._

**Sample Response (200 OK):**
{
"message": "Successfully logged out",
"detail": "Access token and refresh token have been revoked"
}

### 7️⃣ Logout from All Devices

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/auth/logout-all` | ✅ Yes (Access Token) | Logout user from all devices by revoking all active sessions and tokens |

**Request Body:**

_No request body; access token must be included in the Authorization header._

**Sample Response (200 OK):**
{
"message": "Successfully logged out from all devices",
"sessions_revoked": 1,
"detail": "You need to login again on all devices"
}

### 8️⃣ Get Current User Profile

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/auth/me` | ✅ Yes (Access Token) | Retrieve the profile details of the currently authenticated user |

**Request Body:**

_No request body; access token must be included in Authorization header._

**Sample Response (200 OK):**
{
"user_id": 3,
"email": "thirukumaran.g2022ai-ds@sece.ac.in",
"first_name": "Thiru",
"last_name": "Kumaran",
"phone_number": "9487410668",
"profile_image": "https://raw.githubusercontent.com/gtk4130987/grocenow/main/products/images/users/users_3_58917a48.jpg",
"is_active": true,
"last_login": "2025-11-11T21:35:28.130493+05:30",
"created_at": "2025-11-12T02:57:34.926191+05:30",
"updated_at": "2025-11-12T03:05:28.123199+05:30"
}

### 9️⃣ Get Active Sessions

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/auth/sessions` | ✅ Yes (Access Token) | Retrieve all active sessions/devices currently logged in for the authenticated user |

**Request Body:**

_No request body; access token must be included in Authorization header._

**Sample Response (200 OK):**
{
"active_sessions": [
{
"family_id": "335ac592-3662-4200-91e9-58bc2f4d6429",
"browser_info": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 Safari/537.36",
"created_at": "2025-11-12T03:05:27.905629+05:30",
"last_rotated_at": "2025-11-12T03:05:27.905629+05:30"
}
]
}

### 10️⃣ Verify Access Token

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/auth/verify-token` | ✅ Yes (Access Token) | Verify if the access token is valid and not revoked |

**Request Body:**

_No request body; access token must be included in Authorization header._

**Sample Response (200 OK):**
{
"valid": true,
"user_id": 3,
"email": "thirukumaran.g2022ai-ds@sece.ac.in"
}

2. User Management

### 11️⃣ List All Users

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/auth/users` | ✅ Yes (Admin only) | Fetch a paginated list of all users (accessible only by admin) |

**Query Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| skip | int | No | Number of records to skip (default: 0, minimum: 0) |
| limit | int | No | Maximum number of records to return (default: 100, min: 1, max: 1000) |

**Sample Request URL:**
/auth/users?skip=0&limit=100

**Sample Response (200 OK):**
[
{
"user_id": 2,
"email": "gtk@grocenow.com",
"first_name": "Thirukumaran",
"last_name": "G",
"phone_number": "9677648663",
"profile_image": "https://raw.githubusercontent.com/gtk4130987/grocenow/main/products/images/users/users_2_904f43cd.jpg",
"is_active": true,
"last_login": null,
"created_at": "2025-11-12T02:49:47.214840+05:30",
"updated_at": "2025-11-12T02:49:47.427449+05:30"
},
{
"user_id": 3,
"email": "thirukumaran.g2022ai-ds@sece.ac.in",
"first_name": "Thiru",
"last_name": "Kumaran",
"phone_number": "9487410668",
"profile_image": "https://raw.githubusercontent.com/gtk4130987/grocenow/main/products/images/users/users_3_58917a48.jpg",
"is_active": true,
"last_login": "2025-11-11T21:35:28.130493+05:30",
"created_at": "2025-11-12T02:57:34.926191+05:30",
"updated_at": "2025-11-12T03:05:28.123199+05:30"
},
{
"user_id": 1,
"email": "admin@grocenow.com",
"first_name": "Admin",
"last_name": "User",
"phone_number": "+919999999999",
"profile_image": null,
"is_active": true,
"last_login": "2025-11-11T21:46:47.216223+05:30",
"created_at": "2025-11-11T21:41:08.301882+05:30",
"updated_at": "2025-11-12T03:16:47.206915+05:30"
}
]

### 12️⃣ Get User Details by ID

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/auth/users/{user_id}` | ✅ Yes (Admin only) | Retrieve detailed user information by user ID (accessible only by admin) |

**Path Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| user_id | int | Yes | ID of the user to fetch details for |

**Sample Response (200 OK):**
{
"user_id": 2,
"email": "gtk@grocenow.com",
"first_name": "Thirukumaran",
"last_name": "G",
"phone_number": "9677648663",
"profile_image": "https://raw.githubusercontent.com/gtk4130987/grocenow/main/products/images/users/users_2_904f43cd.jpg",
"is_active": true,
"last_login": null,
"created_at": "2025-11-12T02:49:47.214840+05:30",
"updated_at": "2025-11-12T02:49:47.427449+05:30"
}

### 13️⃣ Admin Update User Profile

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| PUT | `/auth/users/{user_id}` | ✅ Yes (Admin only) | Update any user's profile information. Only provided fields will be updated. Supports multipart form data and optional file upload |

**Path Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| user_id | int | Yes | ID of the user to update |

**Request Body (multipart/form-data):**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| email | string | No | New user email address |
| first_name | string | No | New first name |
| last_name | string | No | New last name |
| phone_number | string | No | New phone number |
| profile_image | string | No | New profile image URL |
| profile_photo | file | No | New profile photo file upload |

**Sample Request (Form Data):**
email=gtk@grocenow.com
first_name=Thirukumaran
last_name=G
phone_number=9677648663
profile_image=https://example.com/newimage.jpg
profile_photo=@/path/to/newphoto.jpg

**Sample Response (200 OK):**
{
"user_id": 2,
"email": "gtk@grocenow.com",
"first_name": "Thirukumaran",
"last_name": "G",
"phone_number": "9677648663",
"profile_image": "https://raw.githubusercontent.com/gtk4130987/grocenow/main/products/images/profiles/user_2_ea99ce33.jpg",
"is_active": true,
"last_login": null,
"created_at": "2025-11-12T02:49:47.214840+05:30",
"updated_at": "2025-11-12T03:17:42.150727+05:30"
}

### 14️⃣ Delete User (Admin Only)

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| DELETE | `/auth/users/{user_id}` | ✅ Yes (Admin only) | Permanently delete a user account by user ID |

**Path Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| user_id | int | Yes | ID of the user to delete |

**Sample Response (200 OK):**
{
"message": "User deleted successfully",
"user_id": 2,
"deleted": true
}

### 15️⃣ Deactivate User Account (Admin Only)

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/auth/users/{user_id}/deactivate` | ✅ Yes (Admin only) | Deactivate a user account by user ID without deleting |

**Path Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| user_id | int | Yes | ID of the user to deactivate |

**Sample Response (200 OK):**
{
"user_id": 2,
"email": "gtk@grocenow.com",
"first_name": "Thirukumaran",
"last_name": "G",
"phone_number": "9677648663",
"profile_image": "https://raw.githubusercontent.com/gtk4130987/grocenow/main/products/images/profiles/user_2_ea99ce33.jpg",
"is_active": false,
"last_login": null,
"created_at": "2025-11-12T02:49:47.214840+05:30",
"updated_at": "2025-11-12T03:18:18.716555+05:30"
}

### 16️⃣ Activate User Account (Admin Only)

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/auth/users/{user_id}/activate` | ✅ Yes (Admin only) | Activate a previously deactivated user account by user ID |

**Path Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| user_id | int | Yes | ID of the user to activate |

**Sample Response (200 OK):**
{
"user_id": 2,
"email": "gtk@grocenow.com",
"first_name": "Thirukumaran",
"last_name": "G",
"phone_number": "9677648663",
"profile_image": "https://raw.githubusercontent.com/gtk4130987/grocenow/main/products/images/profiles/user_2_ea99ce33.jpg",
"is_active": true,
"last_login": null,
"created_at": "2025-11-12T02:49:47.214840+05:30",
"updated_at": "2025-11-12T03:17:42.150727+05:30"
}

### 17️⃣ List All Roles

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/auth/roles` | ✅ Yes (Admin only) | Retrieve a list of all roles in the system |

**Request Body:**

_No request body; access token must be included in Authorization header._

**Sample Response (200 OK):**
[
{
"role_id": 1,
"role_name": "admin",
"description": "Administrator with full access",
"is_active": true
},
{
"role_id": 2,
"role_name": "customer",
"description": "Regular customer",
"is_active": true
}
]

### 18️⃣ Create New Role

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/auth/roles` | ✅ Yes (Admin only) | Create a new role with name and optional description |

**Request Body (multipart/form-data):**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| role_name | string | Yes | Name of the new role |
| description | string | No | Description of the role (optional) |

**Sample Request (Form Data):**
role_name=Delivery
description=Delivery partner

**Sample Response (200 OK):**
{
"message": "Role created successfully",
"role_id": 3,
"role_name": "Delivery",
"description": "Delivery partner"
}

### 19️⃣ Get User Roles

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/auth/users/{user_id}/roles` | ✅ Yes (Admin only) | Retrieve all roles assigned to a specific user by user ID |

**Path Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| user_id | int | Yes | ID of the user whose roles are to be fetched |

**Sample Response (200 OK):**
{
"user_id": 2,
"roles": [
{
"role_id": 2,
"role_name": "customer"
}
]
}

### 20️⃣ Assign Role to User

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/auth/users/{user_id}/roles/{role_id}` | ✅ Yes (Admin only) | Assign a specific role to a user by user ID and role ID |

**Path Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| user_id | int | Yes | ID of the user to assign the role to |
| role_id | int | Yes | ID of the role to assign |

**Sample Response (200 OK):**
{
"message": "Role assigned successfully",
"user_id": 2,
"role_id": 3,
"role_name": "Delivery"
}

### 21️⃣ Delete Role

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| DELETE | `/auth/roles/{role_id}` | ✅ Yes (Admin only) | Permanently delete a role by role ID. Note: This action removes all user assignments of this role |

**Path Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| role_id | int | Yes | ID of the role to delete |

**Sample Response (200 OK):**
{
"message": "Role deleted successfully",
"role_id": 3,
"role_name": "Delivery",
"deleted": true
}

### 22️⃣ List All Scopes

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/auth/scopes` | ✅ Yes (Admin only) | Retrieve a list of all scopes/permissions defined in the system |

**Request Body:**

_No request body; access token must be included in Authorization header._

**Sample Response (200 OK):**
[
{
"scope_id": 1,
"scope_name": "read",
"description": "Read access to resources"
},
{
"scope_id": 2,
"scope_name": "write",
"description": "Write/Create access to resources"
},
{
"scope_id": 3,
"scope_name": "delete",
"description": "Delete access to resources"
},
{
"scope_id": 4,
"scope_name": "admin",
"description": "Full admin access"
}
]

### 23️⃣ Create New Scope

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/auth/scopes` | ✅ Yes (Admin only) | Create a new scope/permission with name and optional description |

**Request Body (multipart/form-data):**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| scope_name | string | Yes | Name of the new scope/permission |
| description | string | No | Description of the scope (optional) |

**Sample Request (Form Data):**
scope_name=gtk
description=all access


**Sample Response (200 OK):**
{
"message": "Scope created successfully",
"scope_id": 5,
"scope_name": "gtk",
"description": "all access"
}

### 24️⃣ Get Role Scopes

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/auth/roles/{role_id}/scopes` | ✅ Yes (Admin only) | Retrieve all scopes/permissions assigned to a specific role |

**Path Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| role_id | int | Yes | ID of the role whose scopes are to be fetched |

**Sample Response (200 OK):**
{
"role_id": 2,
"role_name": "customer",
"scopes": [
{
"scope_id": 1,
"scope_name": "read"
}
]
}


### 25️⃣ Assign Scope to Role

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/auth/roles/{role_id}/scopes/{scope_id}` | ✅ Yes (Admin only) | Assign a specific scope/permission to a role by role ID and scope ID |

**Path Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| role_id | int | Yes | ID of the role to assign the scope to |
| scope_id | int | Yes | ID of the scope/permission to assign |

**Sample Response (200 OK):**
{
"message": "Scope assigned to role successfully",
"role_id": 2,
"role_name": "customer",
"scope_id": 5,
"scope_name": "gtk"
}


### 26️⃣ Remove Scope from Role

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| DELETE | `/auth/roles/{role_id}/scopes/{scope_id}` | ✅ Yes (Admin only) | Remove a specific scope/permission from a role by role ID and scope ID |

**Path Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| role_id | int | Yes | ID of the role to remove the scope from |
| scope_id | int | Yes | ID of the scope/permission to remove |

**Sample Response (204 No Content):**

_No content in response body; indicates successful removal._


### 27️⃣ Delete Scope

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| DELETE | `/auth/scopes/{scope_id}` | ✅ Yes (Admin only) | Permanently delete a scope/permission by scope ID. Note: This action removes all role assignments of this scope |

**Path Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| scope_id | int | Yes | ID of the scope to delete |

**Sample Response (200 OK):**
{
"message": "Scope deleted successfully",
"scope_id": 5,
"scope_name": "gtk",
"deleted": true
}

3. User Profile


### 28️⃣ Get My Profile

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/users/me` | ✅ Yes (Access Token) | Retrieve the profile details of the currently authenticated user |

**Request Body:**

_No request body; access token must be included in Authorization header._

**Sample Response (200 OK):**

{
"user_id": 2,
"email": "thirukumaran.g2022ai-ds@sece.ac.in",
"first_name": "Thirukumaran",
"last_name": "ganesan",
"phone_number": "9677655471",
"profile_image": "https://raw.githubusercontent.com/gtk4130987/grocenow/main/products/images/users/user_2_1763014337_e4c17f7a.png?v=1763014339",
"is_active": true,
"last_login": "2025-11-13T06:23:21.746337+05:30",
"created_at": "2025-11-12T06:02:48.404209+05:30",
"updated_at": "2025-11-13T11:53:21.743402+05:30"
}

### 29️⃣ Update My Profile

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| PUT | `/users/me` | ✅ Yes (Access Token) | Update the authenticated user's profile information with optional profile photo upload |

**Request Body (multipart/form-data):**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| first_name | string | No | Updated first name |
| last_name | string | No | Updated last name |
| phone_number | string | No | Updated phone number |
| profile_image | string | No | Updated profile image URL |
| profile_photo | file | No | Profile photo file upload (image/jpeg or image/png) |

**Sample Request (Form Data):**
first_name=Thirukumaran
last_name=ganesan
phone_number=9677648663
profile_photo=@/path/to/newphoto.png

**Sample Response (200 OK):**

{
"user_id": 2,
"email": "thirukumaran.g2022ai-ds@sece.ac.in",
"first_name": "Thirukumaran",
"last_name": "ganesan",
"phone_number": "9677648663",
"profile_image": "https://raw.githubusercontent.com/gtk4130987/grocenow/main/products/images/users/user_2_1763015042_50498cf6.png?v=1763015044",
"is_active": true,
"last_login": "2025-11-13T06:23:21.746337+05:30",
"created_at": "2025-11-12T06:02:48.404209+05:30",
"updated_at": "2025-11-13T11:54:02.597785+05:30"
}

4. User Address management

### 30️⃣ Get My Addresses

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/users/addresses` | ✅ Yes (Access Token) | Retrieve all saved addresses for the currently authenticated user |

**Request Body:**

_No request body; access token must be included in Authorization header._

**Sample Response (200 OK):**

[
{
"address_id": 1,
"user_id": 2,
"address_type": "home",
"full_name": "Thirukumaran",
"phone_number": "9677648663",
"address_line1": "9/10,sevalpatti south street",
"address_line2": "string",
"city": "Rajapalayam",
"state": "Tamilnadu",
"postal_code": "626117",
"country_code": "IN",
"latitude": 0,
"longitude": 0,
"is_default": true,
"created_at": "2025-11-13T11:44:09.275243+05:30",
"updated_at": "2025-11-13T11:45:22.137324+05:30"
}
]

### 31️⃣ Create My Address

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/users/addresses` | ✅ Yes (Access Token) | Create a new address for the currently authenticated user |

**Request Body (multipart/form-data):**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| address_type | string | Yes | Type of address (home, work, or other) |
| full_name | string | Yes | Full name for this address |
| phone_number | string | Yes | Contact phone number |
| address_line1 | string | Yes | Primary address line |
| address_line2 | string | No | Secondary address line (optional) |
| city | string | Yes | City name |
| state | string | Yes | State name |
| postal_code | string | Yes | Postal/ZIP code |
| country_code | string | No | Country code (default: "IN") |
| latitude | float | No | Geographic latitude (optional) |
| longitude | float | No | Geographic longitude (optional) |
| is_default | boolean | No | Set as default address (default: false) |

**Sample Request (Form Data):**
address_type=14a
full_name=Vasanthi
phone_number=9677648663
address_line1=Nellaiyappar complex upstairs
address_line2=string
city=Rajapalayam
state=Tamilnadu
postal_code=626117
country_code=IN
latitude=0
longitude=0
is_default=true

**Sample Response (201 Created):**
{
"address_id": 2,
"user_id": 2,
"address_type": "14a",
"full_name": "Vasanthi",
"phone_number": "9677648663",
"address_line1": "Nellaiyappar complex upstairs",
"address_line2": "string",
"city": "Rajapalayam",
"state": "Tamilnadu",
"postal_code": "626117",
"country_code": "IN",
"latitude": 0,
"longitude": 0,
"is_default": true,
"created_at": "2025-11-13T11:55:36.554322+05:30",
"updated_at": "2025-11-13T11:55:36.554322+05:30"
}


### 32️⃣ Update My Address

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| PUT | `/users/addresses/{address_id}` | ✅ Yes (Access Token) | Update an existing address for the authenticated user. Only provided fields will be updated |

**Path Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| address_id | int | Yes | ID of the address to update |

**Request Body (multipart/form-data):**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| address_type | string | No | Type of address (home, work, or other) |
| full_name | string | No | Full name for this address |
| phone_number | string | No | Contact phone number |
| address_line1 | string | No | Primary address line |
| address_line2 | string | No | Secondary address line |
| city | string | No | City name |
| state | string | No | State name |
| postal_code | string | No | Postal/ZIP code |
| latitude | float | No | Geographic latitude |
| longitude | float | No | Geographic longitude |
| is_default | boolean | No | Set as default address |

**Sample Request (Form Data):**
postal_code=626118


**Sample Response (200 OK):**

{
"address_id": 2,
"user_id": 2,
"address_type": "14a",
"full_name": "Vasanthi",
"phone_number": "9677648663",
"address_line1": "Nellaiyappar complex upstairs",
"address_line2": "string",
"city": "Rajapalayam",
"state": "Tamilnadu",
"postal_code": "626118",
"country_code": "IN",
"latitude": 0,
"longitude": 0,
"is_default": true,
"created_at": "2025-11-13T11:55:36.554322+05:30",
"updated_at": "2025-11-13T11:56:10.393810+05:30"
}


### 33️⃣ Delete My Address

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| DELETE | `/users/addresses/{address_id}` | ✅ Yes (Access Token) | Delete a specific address belonging to the authenticated user |

**Path Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| address_id | int | Yes | ID of the address to delete |

**Sample Response (200 OK):**

{
"message": "Address deleted successfully",
"address_id": 1,
"deleted": true
}

### 34️⃣ Set Default Address

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/users/addresses/{address_id}/set-default` | ✅ Yes (Access Token) | Set a specific address as the default for the authenticated user |

**Path Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| address_id | int | Yes | ID of the address to set as default |

**Sample Response (200 OK):**

{
"address_id": 2,
"user_id": 2,
"address_type": "14a",
"full_name": "Vasanthi",
"phone_number": "9677648663",
"address_line1": "Nellaiyappar complex upstairs",
"address_line2": "string",
"city": "Rajapalayam",
"state": "Tamilnadu",
"postal_code": "626118",
"country_code": "IN",
"latitude": 0,
"longitude": 0,
"is_default": true,
"created_at": "2025-11-13T11:55:36.554322+05:30",
"updated_at": "2025-11-13T11:56:28.663481+05:30"
}

### 35️⃣ Create Category

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/categories` | ✅ Yes (Admin only) | Create a new product category with optional image upload |

**Request Body (multipart/form-data):**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| name | string | Yes | Name of the category |
| description | string | No | Description of the category (optional) |
| image | file | No | Category image file upload (JPEG, PNG) |

**Sample Request (Form Data):**
name=snacks
description=good quality snacks
image=@/path/to/category_image.jpg


**Sample Response (201 Created):**
{
"category_id": 11,
"name": "snacks",
"description": "good quality snacks",
"image_url": "https://raw.githubusercontent.com/gtk4130987/grocenow/main/products/images/categories/category_11_1763054614_11d0562c.jpg?v=1763054617",
"is_active": true,
"created_at": "2025-11-13T22:53:34.960876+05:30"
}

### 36️⃣ List All Categories

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/categories` | ✅ Yes (Admin only) | Retrieve a paginated list of all active categories |

**Query Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| skip | int | No | Number of records to skip (default: 0) |
| limit | int | No | Maximum number of records to return (default: 100) |

**Sample Request URL:**
/categories?skip=0&limit=100

**Sample Response (200 OK):**

[
{
"category_id": 1,
"name": "Vegetables",
"description": "Fresh organic vegetables",
"image_url": null,
"is_active": true,
"created_at": "2025-11-13T12:08:03.489000+05:30"
},
{
"category_id": 2,
"name": "Fruits",
"description": "Fresh seasonal fruits",
"image_url": null,
"is_active": true,
"created_at": "2025-11-13T12:08:03.506771+05:30"
},
{
"category_id": 11,
"name": "snacks",
"description": "string",
"image_url": "https://raw.githubusercontent.com/gtk4130987/grocenow/main/products/images/categories/category_11_1763054680_e2427078.png?v=1763054683",
"is_active": true,
"created_at": "2025-11-13T22:53:34.960876+05:30"
}
]


### 37️⃣ Get Category by ID

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/categories/{category_id}` | ✅ Yes (Admin only) | Retrieve detailed information for a specific category by its ID |

**Path Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| category_id | int | Yes | ID of the category to retrieve |

**Sample Response (200 OK):**
{
"category_id": 11,
"name": "snacks",
"description": "good quality snacks",
"image_url": "https://raw.githubusercontent.com/gtk4130987/grocenow/main/products/images/categories/category_11_1763054614_11d0562c.jpg?v=1763054617",
"is_active": true,
"created_at": "2025-11-13T22:53:34.960876+05:30"
}


### 38️⃣ Update Category

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| PUT | `/categories/{category_id}` | ✅ Yes (Admin only) | Update an existing category with optional image replacement. Only provided fields will be updated |

**Path Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| category_id | int | Yes | ID of the category to update |

**Request Body (multipart/form-data):**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| name | string | No | Updated category name |
| description | string | No | Updated category description |
| image | file | No | New category image file (replaces existing if provided) |

**Sample Request (Form Data):**

description=string
image=@/path/to/newimage.png

**Sample Response (200 OK):**
{
"category_id": 11,
"name": "snacks",
"description": "string",
"image_url": "https://raw.githubusercontent.com/gtk4130987/grocenow/main/products/images/categories/category_11_1763054680_e2427078.png?v=1763054683",
"is_active": true,
"created_at": "2025-11-13T22:53:34.960876+05:30"
}

### 39️⃣ Delete Category

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| DELETE | `/categories/{category_id}` | ✅ Yes (Admin only) | Permanently delete a category and its associated image |

**Path Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| category_id | int | Yes | ID of the category to delete |

**Sample Response (200 OK):**
{
"message": "Category deleted successfully",
"category_id": 9
}

### 40️⃣ Create Subcategory

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/subcategories` | ✅ Yes (Admin only) | Create a new subcategory under an existing category with optional image upload |

**Request Body (multipart/form-data):**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| category_id | int | Yes | ID of the parent category |
| name | string | Yes | Name of the subcategory |
| description | string | No | Description of the subcategory (optional) |
| hsn_code | string | No | HSN (Harmonized System of Nomenclature) code for GST classification in India (optional) |
| image | file | No | Subcategory image file upload (JPEG, PNG) |

**Sample Request (Form Data):**
category_id=1
name=fresh vegetables
description=good quality vegetable
hsn_code=2333
image=@/path/to/subcategory_image.png

text

**Sample Response (201 Created):**
{
"subcategory_id": 11,
"category_id": 1,
"name": "fresh vegetables",
"description": "good quality vegetable",
"image_url": "https://raw.githubusercontent.com/gtk4130987/grocenow/main/products/images/subcategories/subcategory_11_1763054938_4394ef03.png?v=1763054939",
"hsn_code": "2333",
"is_active": true,
"created_at": "2025-11-13T22:58:58.026707+05:30"
}

### 41️⃣ List Subcategories by Category

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/categories/{category_id}/subcategories` | ✅ Yes (Admin only) | Retrieve all subcategories under a specific category |

**Path Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| category_id | int | Yes | ID of the parent category |

**Sample Response (200 OK):**
[
{
"subcategory_id": 11,
"category_id": 1,
"name": "fresh vegetables",
"description": "good quality vegetable",
"image_url": "https://raw.githubusercontent.com/gtk4130987/grocenow/main/products/images/subcategories/subcategory_11_1763054938_4394ef03.png?v=1763054939",
"hsn_code": "2333",
"is_active": true,
"created_at": "2025-11-13T22:58:58.026707+05:30"
}
]


### 42️⃣ Get Subcategory by ID

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/subcategories/{subcategory_id}` | ✅ Yes (Admin only) | Retrieve detailed information for a specific subcategory by its ID |

**Path Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| subcategory_id | int | Yes | ID of the subcategory to retrieve |

**Sample Response (200 OK):**
{
"subcategory_id": 11,
"category_id": 1,
"name": "fresh vegetables",
"description": "good quality vegetable",
"image_url": "https://raw.githubusercontent.com/gtk4130987/grocenow/main/products/images/subcategories/subcategory_11_1763054938_4394ef03.png?v=1763054939",
"hsn_code": "2333",
"is_active": true,
"created_at": "2025-11-13T22:58:58.026707+05:30"
}


**Error Response (404 Not Found):**
{
"detail": "Subcategory not found"
}

### 43️⃣ Update Subcategory

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| PUT | `/subcategories/{subcategory_id}` | ✅ Yes (Admin only) | Update an existing subcategory with optional image replacement |

**Path Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| subcategory_id | int | Yes | ID of the subcategory to update |

**Request Body (multipart/form-data):**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| name | string | No | Updated subcategory name |
| description | string | No | Updated description |
| hsn_code | string | No | Updated HSN code |
| image | file | No | New subcategory image file (replaces existing if provided) |

**Sample Request (Form Data):**
description=string
image=@/path/to/newimage.png

text

**Sample Response (200 OK):**
{
"subcategory_id": 11,
"category_id": 1,
"name": "fresh vegetables",
"description": "string",
"image_url": "https://raw.githubusercontent.com/gtk4130987/grocenow/main/products/images/subcategories/subcategory_11_1763055008_f39b3447.png?v=1763055009",
"hsn_code": "2333",
"is_active": true,
"created_at": "2025-11-13T22:58:58.026707+05:30"
}

### 44️⃣ Delete Subcategory

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| DELETE | `/subcategories/{subcategory_id}` | ✅ Yes (Admin only) | Permanently delete a subcategory and its associated image |

**Path Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| subcategory_id | int | Yes | ID of the subcategory to delete |

**Sample Response (200 OK):**
{
"message": "Subcategory deleted successfully",
"subcategory_id": 1
}


### 45️⃣ Create Brand

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/brands` | ✅ Yes (Admin only) | Create a new brand with optional logo upload |

**Request Body (multipart/form-data):**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| name | string | Yes | Name of the brand |
| description | string | No | Description of the brand (optional) |
| website_url | string | No | Brand's website URL (optional) |
| logo | file | No | Brand logo image file upload (JPEG, PNG) |

**Sample Request (Form Data):**
name=gtk
description=good quality product
website_url=gtk.com
logo=@/path/to/logo.jpg

text

**Sample Response (201 Created):**
{
"brand_id": 11,
"name": "gtk",
"description": "good quality product",
"logo_url": "https://raw.githubusercontent.com/gtk4130987/grocenow/main/products/images/brands/brand_11_1763055226_5e95cad6.jpg?v=1763055228",
"website_url": "gtk.com",
"is_active": true,
"created_at": "2025-11-13T23:03:46.414193+05:30"
}

### 46️⃣ List All Brands

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/brands` | ✅ Yes (Admin only) | Retrieve a paginated list of all active brands |

**Query Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| skip | int | No | Number of records to skip (default: 0) |
| limit | int | No | Maximum number of records to return (default: 100) |

**Sample Request URL:**
/brands?skip=0&limit=100

**Sample Response (200 OK):**
[
{
"brand_id": 1,
"name": "Fresh Farms",
"description": "Organic farm products",
"logo_url": null,
"website_url": "https://freshfarms.in",
"is_active": true,
"created_at": "2025-11-13T12:08:03.620910+05:30"
},
{
"brand_id": 2,
"name": "Pure Organic",
"description": "100% organic certified",
"logo_url": null,
"website_url": "https://pureorganic.in",
"is_active": true,
"created_at": "2025-11-13T12:08:03.633889+05:30"
}
]

### 47️⃣ Get Brand by ID

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/brands/{brand_id}` | ✅ Yes (Admin only) | Retrieve detailed information about a specific brand by its ID |

**Path Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| brand_id | int | Yes | ID of the brand to retrieve |

**Sample Response (200 OK):**
{
"brand_id": 11,
"name": "gtk",
"description": "good quality product",
"logo_url": "https://raw.githubusercontent.com/gtk4130987/grocenow/main/products/images/brands/brand_11_1763055226_5e95cad6.jpg?v=1763055228",
"website_url": "gtk.com",
"is_active": true,
"created_at": "2025-11-13T23:03:46.414193+05:30"
}
**Error Response (404 Not Found):**
{
"detail": "Brand not found"
}

### 48️⃣ Update Brand

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| PUT | `/brands/{brand_id}` | ✅ Yes (Admin only) | Update an existing brand with optional logo replacement |

**Path Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| brand_id | int | Yes | ID of the brand to update |

**Request Body (multipart/form-data):**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| name | string | No | Updated brand name |
| description | string | No | Updated brand description |
| website_url | string | No | Updated brand website URL |
| logo | file | No | New brand logo image file (replaces existing if provided) |

**Sample Request (Form Data):**

name=gtk's
description=string
logo=@/path/to/newlogo.jpg

text

**Sample Response (200 OK):**
{
"brand_id": 11,
"name": "gtk's",
"description": "string",
"logo_url": "https://raw.githubusercontent.com/gtk4130987/grocenow/main/products/images/brands/brand_11_1763055288_53160abe.jpg?v=1763055289",
"website_url": "gtk.com",
"is_active": true,
"created_at": "2025-11-13T23:03:46.414193+05:30"
}


### 49️⃣ Delete Brand

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| DELETE | `/brands/{brand_id}` | ✅ Yes (Admin only) | Permanently delete a brand and its associated logo |

**Path Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| brand_id | int | Yes | ID of the brand to delete |

**Sample Response (200 OK):**

{
"message": "Brand deleted successfully",
"brand_id": 1
}


### 50️⃣ Browse Categories (Public)

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/categories` | ❌ No | Browse all active product categories with images, available publicly |

**Query Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| skip | int | No | Number of records to skip for pagination (default: 0) |
| limit | int | No | Maximum number of records to return (default: 100) |

**Sample Request URL:**
/categories?skip=0&limit=100


**Sample Response (200 OK):**
[
{
"category_id": 1,
"name": "Vegetables",
"description": "Fresh organic vegetables",
"image_url": null,
"is_active": true,
"created_at": "2025-11-13T12:08:03.489000+05:30"
},
{
"category_id": 11,
"name": "snacks",
"description": "string",
"image_url": "https://raw.githubusercontent.com/gtk4130987/grocenow/main/products/images/categories/category_11_1763054680_e2427078.png?v=1763054683",
"is_active": true,
"created_at": "2025-11-13T22:53:34.960876+05:30"
}
]



### 51️⃣ Get Category Details (Public)

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/categories/{category_id}` | ❌ No | Retrieve detailed information about an active category by its ID (public access) |

**Path Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| category_id | int | Yes | ID of the category to retrieve |

**Sample Response (200 OK):**
{
"category_id": 1,
"name": "Vegetables",
"description": "Fresh organic vegetables",
"image_url": null,
"is_active": true,
"created_at": "2025-11-13T12:08:03.489000+05:30"
}

text

**Error Response (404 Not Found):**
{
"detail": "Category not found"
}

### 52️⃣ Get Products by Category (Public)

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/categories/{category_id}/products` | ❌ No | Retrieve all active products within a specific category with optional sorting and pagination. Includes product variants and images |

**Path Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| category_id | int | Yes | ID of the category to fetch products from |

**Query Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| skip | int | No | Number of records to skip for pagination (default: 0) |
| limit | int | No | Maximum number of records to return (default: 20, max: 100) |
| sort_by | string | No | Sort option (`price_asc`, `price_desc`, `name_asc`, `name_desc`, `newest`) - default is `newest` |

**Sort Options Explanation:**

- `price_asc` - Sort products by variant price low to high  
- `price_desc` - Sort products by variant price high to low  
- `name_asc` - Sort products alphabetically A to Z  
- `name_desc` - Sort products alphabetically Z to A  
- `newest` - Sort products by newest first (default)  

**Sample Request URL:**
/categories/1/products?skip=0&limit=20&sort_by=price_asc

text

**Sample Response (200 OK):**
[
{
"product_id": 1,
"category_id": 1,
"subcategory_id": null,
"brand_id": null,
"name": "Tomato",
"description": "Fresh red tomatoes, locally sourced",
"is_active": true,
"created_at": "2025-11-13T12:08:03.673560+05:30",
"variants": [
{
"variant_id": 1,
"product_id": 1,
"variant_name": "Tomato - 500g",
"price": "50.00",
"cost_price": "45.00",
"quantity": 94,
"barcode": "8901234500001",
"hsn_code": "07020000",
"gst_rate": "0.00",
"is_default": true,
"is_active": true,
"created_at": "2025-11-13T12:08:03.690779+05:30"
},
{
"variant_id": 2,
"product_id": 1,
"variant_name": "Tomato - 1kg",
"price": "90.00",
"cost_price": "80.00",
"quantity": 100,
"barcode": "8901234500002",
"hsn_code": "07020000",
"gst_rate": "0.00",
"is_default": false,
"is_active": true,
"created_at": "2025-11-13T12:08:03.705863+05:30"
}
],
"images": []
}
]


### 53️⃣ Browse Subcategories (Public)

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/subcategories` | ❌ No | Browse all active subcategories with images, optionally filtered by parent category ID |

**Query Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| category_id | int | No | Filter subcategories by this category ID |
| skip | int | No | Number of records to skip for pagination (default: 0) |
| limit | int | No | Maximum number of records to return (default: 100) |

**Sample Request URL:**
/subcategories?category_id=1&skip=0&limit=100

text

**Sample Response (200 OK):**
[
{
"subcategory_id": 11,
"category_id": 1,
"name": "fresh vegetables",
"description": "string",
"image_url": "https://raw.githubusercontent.com/gtk4130987/grocenow/main/products/images/subcategories/subcategory_11_1763055008_f39b3447.png?v=1763055009",
"hsn_code": "2333",
"is_active": true,
"created_at": "2025-11-13T22:58:58.026707+05:30"
}
]

### 55️⃣ Get Products by Subcategory (Public)

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/subcategories/{subcategory_id}/products` | ❌ No | Retrieve all active products within a specific subcategory with optional sorting and pagination. Includes product variants and images |

**Path Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| subcategory_id | int | Yes | ID of the subcategory to fetch products from |

**Query Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| skip | int | No | Number of records to skip for pagination (default: 0) |
| limit | int | No | Maximum number of records to return (default: 20, max: 100) |
| sort_by | string | No | Sort option (`price_asc`, `price_desc`, `name_asc`, `name_desc`, `newest`) - default is `newest` |

**Sort Options:**

- `price_asc`: Low to high price  
- `price_desc`: High to low price  
- `name_asc`: Alphabetical A-Z  
- `name_desc`: Alphabetical Z-A  
- `newest`: Most recently added (default)  

**Sample Request URL:**
/subcategories/2/products?skip=0&limit=20&sort_by=price_asc

text

**Sample Response (200 OK):**
[
{
"product_id": 2,
"category_id": 2,
"subcategory_id": 2,
"brand_id": 2,
"name": "Apple",
"description": "Red delicious apples, crispy and sweet",
"is_active": true,
"created_at": "2025-11-13T12:08:03.710188+05:30",
"variants": [
{
"variant_id": 3,
"product_id": 2,
"variant_name": "Apple - 500g",
"price": "120.00",
"cost_price": "100.00",
"quantity": 96,
"barcode": "8901234510001",
"hsn_code": "08081000",
"gst_rate": "0.00",
"is_default": true,
"is_active": true,
"created_at": "2025-11-13T12:08:03.714343+05:30"
},
{
"variant_id": 4,
"product_id": 2,
"variant_name": "Apple - 1kg",
"price": "220.00",
"cost_price": "190.00",
"quantity": 100,
"barcode": "8901234510002",
"hsn_code": "08081000",
"gst_rate": "0.00",
"is_default": false,
"is_active": true,
"created_at": "2025-11-13T12:08:03.718745+05:30"
}
],
"images": []
}
]

### 56️⃣ Browse Brands (Public)

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/brands` | ❌ No | Browse all active brands with logos, available publicly |

**Query Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| skip | int | No | Number of records to skip for pagination (default: 0) |
| limit | int | No | Maximum number of records to return (default: 100) |

**Sample Request URL:**
/brands?skip=0&limit=100

text

**Sample Response (200 OK):**
[
{
"brand_id": 2,
"name": "Pure Organic",
"description": "100% organic certified",
"logo_url": null,
"website_url": "https://pureorganic.in",
"is_active": true,
"created_at": "2025-11-13T12:08:03.633889+05:30"
},
{
"brand_id": 11,
"name": "gtk's",
"description": "string",
"logo_url": "https://raw.githubusercontent.com/gtk4130987/grocenow/main/products/images/brands/brand_11_1763055288_53160abe.jpg?v=1763055289",
"website_url": "gtk.com",
"is_active": true,
"created_at": "2025-11-13T23:03:46.414193+05:30"
}
]

### 57️⃣ Get Brand Details (Public)

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/brands/{brand_id}` | ❌ No | Retrieve detailed information about an active brand by its ID (public access) |

**Path Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| brand_id | int | Yes | ID of the brand to retrieve |

**Sample Response (200 OK):**
{
"brand_id": 11,
"name": "gtk's",
"description": "string",
"logo_url": "https://raw.githubusercontent.com/gtk4130987/grocenow/main/products/images/brands/brand_11_1763055288_53160abe.jpg?v=1763055289",
"website_url": "gtk.com",
"is_active": true,
"created_at": "2025-11-13T23:03:46.414193+05:30"
}

### 58️⃣ Get Products by Brand (Public)

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/brands/{brand_id}/products` | ❌ No | Retrieve all active products associated with a specific brand, with optional sorting and pagination. Includes product variants and images |

**Path Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| brand_id | int | Yes | ID of the brand to fetch products from |

**Query Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| skip | int | No | Number of records to skip for pagination (default: 0) |
| limit | int | No | Maximum number of records to return (default: 20, max: 100) |
| sort_by | string | No | Sort option (`price_asc`, `price_desc`, `name_asc`, `name_desc`, `newest`) - default is `newest` |

**Sort Options:**

- `price_asc`: Low to high price  
- `price_desc`: High to low price  
- `name_asc`: Alphabetical A-Z  
- `name_desc`: Alphabetical Z-A  
- `newest`: Most recently added (default)  

**Sample Request URL:**
/brands/2/products?skip=0&limit=20&sort_by=price_asc

text

**Sample Response (200 OK):**
[
{
"product_id": 2,
"category_id": 2,
"subcategory_id": 2,
"brand_id": 2,
"name": "Apple",
"description": "Red delicious apples, crispy and sweet",
"is_active": true,
"created_at": "2025-11-13T12:08:03.710188+05:30",
"variants": [
{
"variant_id": 3,
"product_id": 2,
"variant_name": "Apple - 500g",
"price": "120.00",
"cost_price": "100.00",
"quantity": 96,
"barcode": "8901234510001",
"hsn_code": "08081000",
"gst_rate": "0.00",
"is_default": true,
"is_active": true,
"created_at": "2025-11-13T12:08:03.714343+05:30"
},
{
"variant_id": 4,
"product_id": 2,
"variant_name": "Apple - 1kg",
"price": "220.00",
"cost_price": "190.00",
"quantity": 100,
"barcode": "8901234510002",
"hsn_code": "08081000",
"gst_rate": "0.00",
"is_default": false,
"is_active": true,
"created_at": "2025-11-13T12:08:03.718745+05:30"
}
],
"images": []
}
]

### 59️⃣ Create Cart Group

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/cart-groups` | ✅ Yes (Access Token) | Create a new cart group for the authenticated user with a specified group name |

**Request Body (form-data):**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| group_name | string | Yes | Name of the cart group to create |

**Sample Request (Form Data):**
group_name=gtk

text

**Sample Response (201 Created):**
[
{
"cart_group_id": 1,
"user_id": 2,
"group_name": "gtk",
"created_at": "2025-11-13T13:44:55.815744+05:30",
"cart_items": [
{
"cart_item_id": 6,
"cart_group_id": 1,
"variant_id": 3,
"quantity": 13,
"unit_price": "120.00",
"sub_total": "1560.00",
"created_at": "2025-11-14T08:29:15.628193+05:30"
}
]
}
]


### 60️⃣ List Cart Groups for User

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/cart-groups` | ✅ Yes (Access Token) | List all cart groups belonging to the currently authenticated user, including their cart items |

**Sample Response (200 OK):**
[
{
"cart_group_id": 2,
"user_id": 2,
"group_name": "gtk",
"created_at": "2025-11-14T08:29:35.314991+05:30",
"cart_items": []
}
]


### 61️⃣ Update Cart Group Name

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| PUT | `/cart-groups/{cart_group_id}` | ✅ Yes (Access Token) | Update the name of a cart group belonging to the authenticated user |

**Path Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| cart_group_id | int | Yes | ID of the cart group to update |

**Request Body (form-data):**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| group_name | string | Yes | New name for the cart group |

**Sample Request (Form Data):**
group_name=gtk's cart


**Sample Response (200 OK):**
{
"cart_group_id": 2,
"user_id": 2,
"group_name": "gtk,s cart",
"created_at": "2025-11-14T08:29:35.314991+05:30",
"cart_items": []
}


### 62️⃣ Delete Cart Group

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| DELETE | `/cart-groups/{cart_group_id}` | ✅ Yes (Access Token) | Delete a cart group belonging to the authenticated user |

**Path Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| cart_group_id | int | Yes | ID of the cart group to delete |

**Response:**

- Status Code: 204 No Content (Success, no body)

**Error Response (404 Not Found):**

### 63️⃣ Duplicate Cart Group

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/cart-groups/{cart_group_id}/duplicate` | ✅ Yes (Access Token) | Duplicate an existing cart group with all its items for the authenticated user. The new group keeps the same name and item properties |

**Path Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| cart_group_id | int | Yes | ID of the cart group to duplicate |

**Sample Response (201 Created):**

{
"cart_group_id": 3,
"user_id": 2,
"group_name": "gtk",
"created_at": "2025-11-14T08:30:13.786067+05:30",
"cart_items": [
{
"cart_item_id": 7,
"cart_group_id": 3,
"variant_id": 3,
"quantity": 13,
"unit_price": "120.00",
"sub_total": "1560.00",
"created_at": "2025-11-14T08:30:13.794616+05:30"
}
]
}

### 64️⃣ Add Item to Cart Group

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/cart-groups/{cart_group_id}/items` | ✅ Yes (Access Token) | Add a product variant item to a specific cart group with the desired quantity |

**Path Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| cart_group_id | int | Yes | ID of the cart group to add the item to |

**Request Body (form-data):**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| variant_id | int | Yes | Product variant ID to add to the cart |
| quantity | int | Yes | Quantity of the variant to add (minimum 1) |

**Validation:**
- Checks if the product variant exists  
- Validates if enough stock is available

**Sample Request (Form Data):**
{
"cart_item_id": 6,
"cart_group_id": 1,
"variant_id": 3,
"quantity": 13,
"unit_price": "120.00",
"sub_total": "1560.00",
"created_at": "2025-11-14T08:29:15.628193+05:30"
}

### 65️⃣ List Items in Cart Group

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/cart-groups/{cart_group_id}/items` | ✅ Yes (Access Token) | List all items within a specific cart group for the authenticated user |

**Path Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| cart_group_id | int | Yes | ID of the cart group to list items from |

**Sample Response (200 OK):**

[
{
"cart_item_id": 6,
"cart_group_id": 1,
"variant_id": 3,
"quantity": 13,
"unit_price": "120.00",
"sub_total": "1560.00",
"created_at": "2025-11-14T08:29:15.628193+05:30"
}
]

### 66️⃣ Update Cart Item Quantity

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| PUT | `/cart-items/{cart_item_id}` | ✅ Yes (Access Token) | Update the quantity of a specific cart item for the authenticated user |

**Path Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| cart_item_id | int | Yes | ID of the cart item to update |

**Request Body (form-data):**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| quantity | int | Yes | New quantity for the cart item (minimum 1) |

**Validation:**
- Validates existence of cart item  
- Validates stock availability of the product variant

**Sample Request (Form Data):**
{
"cart_item_id": 6,
"cart_group_id": 1,
"variant_id": 3,
"quantity": 2,
"unit_price": "120.00",
"sub_total": "240.00",
"created_at": "2025-11-14T08:29:15.628193+05:30"
}

### 67️⃣ Get Total Number of Products in Cart Group

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/cart-groups/{cart_group_id}/total-products` | ✅ Yes (Access Token) | Retrieve the total number of unique products in a specific cart group for the authenticated user |

**Path Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| cart_group_id | int | Yes | ID of the cart group |

**Sample Response (200 OK):**
{
"total_products": 2
}

### 68️⃣ Get Total Revenue (Cart Value) in Cart Group

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/cart-groups/{cart_group_id}/total-revenue` | ✅ Yes (Access Token) | Retrieve the total revenue (cart value) of all items in a specific cart group for the authenticated user |

**Path Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| cart_group_id | int | Yes | ID of the cart group |

**Sample Response (200 OK):**
{
"total_revenue": "240.00"
}


### 69️⃣ Create Wishlist Group

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/wishlist-groups` | ✅ Yes (Access Token) | Create a new wishlist group for the authenticated user, with optional setting as the default group |

**Request Body (form-data):**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| group_name | string | Yes | Name of the wishlist group |
| is_default | bool | No | Set this group as the default wishlist (default is false) |

**Functionality:**

- If `is_default` is true, unset the default flag from other wishlist groups of the user  
- Prevent duplicate group names for the same user  

**Sample Request (Form Data):**
group_name=gtk
is_default=false

text

**Sample Response (201 Created):**
[
{
"wishlist_group_id": 1,
"user_id": 2,
"group_name": "gtk",
"is_default": false,
"created_at": "2025-11-14T08:41:16.352600+05:30",
"wishlist_items": [
{
"wishlist_item_id": 1,
"wishlist_group_id": 1,
"variant_id": 4,
"created_at": "2025-11-14T08:41:51.800113+05:30"
}
]
}
]

### 70️⃣ List Wishlist Groups for User

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/wishlist-groups` | ✅ Yes (Access Token) | List all wishlist groups belonging to the currently authenticated user, including their wishlist items |

**Sample Response (200 OK):**
[
{
"wishlist_group_id": 1,
"user_id": 2,
"group_name": "gtk",
"is_default": false,
"created_at": "2025-11-14T08:41:16.352600+05:30",
"wishlist_items": []
}
]


### 71️⃣ Update Wishlist Group

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| PUT | `/wishlist-groups/{wishlist_group_id}` | ✅ Yes (Access Token) | Update the name or default status of a wishlist group belonging to the authenticated user |

**Path Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| wishlist_group_id | int | Yes | ID of the wishlist group to update |

**Request Body (form-data):**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| group_name | string | No | New name for the wishlist group |
| is_default | bool | No | Set or unset the group as default wishlist |

**Sample Response (200 OK):**
{
"wishlist_group_id": 1,
"user_id": 2,
"group_name": "gtk",
"is_default": false,
"created_at": "2025-11-14T08:41:16.352600+05:30",
"wishlist_items": []
}

text

**Error Response (404 Not Found):**
{
"detail": "Wishlist group not found"
}


### 72️⃣ Add Item to Wishlist Group

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/wishlist-groups/{wishlist_group_id}/items` | ✅ Yes (Access Token) | Add a product variant to a specific wishlist group. If the item already exists in the group, it returns the existing item |

**Path Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| wishlist_group_id | int | Yes | ID of the wishlist group to add the item to |

**Request Body (form-data):**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| variant_id | int | Yes | Product variant ID to add to the wishlist |

**Behavior:**

- Returns existing item if variant already in wishlist group  
- Adds new item to wishlist group otherwise  

**Sample Request (Form Data):**
variant_id=4

text

**Sample Response (201 Created):**
{
"wishlist_item_id": 1,
"wishlist_group_id": 1,
"variant_id": 4,
"created_at": "2025-11-14T08:41:51.800113+05:30"
}

### 73️⃣ List Items in Wishlist Group

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/wishlist-groups/{wishlist_group_id}/items` | ✅ Yes (Access Token) | Retrieve all items in a specific wishlist group for the authenticated user |

**Path Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| wishlist_group_id | int | Yes | ID of the wishlist group |

**Sample Response (200 OK):**
[
{
"wishlist_item_id": 1,
"wishlist_group_id": 1,
"variant_id": 4,
"created_at": "2025-11-14T08:41:51.800113+05:30"
}
]

### 74️⃣ Duplicate Wishlist Group

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/wishlist-groups/{wishlist_group_id}/duplicate` | ✅ Yes (Access Token) | Duplicate an existing wishlist group with all its items for the authenticated user. The new group retains the same name but is not set as default |

**Path Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| wishlist_group_id | int | Yes | ID of the wishlist group to duplicate |

**Sample Response (201 Created):**
{
"wishlist_group_id": 2,
"user_id": 2,
"group_name": "gtk",
"is_default": false,
"created_at": "2025-11-14T08:42:30.023981+05:30",
"wishlist_items": [
{
"wishlist_item_id": 2,
"wishlist_group_id": 2,
"variant_id": 4,
"created_at": "2025-11-14T08:42:30.037314+05:30"
}
]


### 84️⃣ List All Orders (Admin)

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/orders` | ✅ Admin Only | List all orders across all users with optional status filter and pagination |

**Query Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| skip | int | No | Number of records to skip for pagination (default: 0) |
| limit | int | No | Maximum number of records to return (default: 100) |
| order_status | string | No | Filter orders by status (e.g., `pending`, `confirmed`, `delivered`, `canceled`) |

**Sample Request URL:**
/orders?skip=0&limit=100&order_status=confirmed

text

**Sample Response (200 OK):**
[
{
"order_id": 4,
"order_number": "ORD202511140904442",
"user_id": 2,
"order_status": "confirmed",
"payment_status": "paid",
"sub_total": "1560.00",
"discount_amount": "0.00",
"delivery_charges": "0.00",
"total_amount": "1560.00",
"delivery_address_id": 1,
"billing_address_id": 1,
"created_at": "2025-11-14T09:04:44.150702+05:30",
"order_items": [
{
"order_item_id": 6,
"order_id": 4,
"variant_id": 3,
"quantity": 13,
"unit_price": "120.00",
"total_price": "1560.00",
"hsn_code": "08081000",
"gst_rate": "0.00",
"gst_amount": "0.00",
"created_at": "2025-11-14T09:04:44.210973+05:30"
}
]
}
]

### 85️⃣ Get Order by ID (Admin)

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/orders/{order_id}` | ✅ Admin Only | Retrieve detailed information of a specific order by ID, accessible by admin users |

**Path Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| order_id | int | Yes | ID of the order to retrieve |

**Sample Response (200 OK):**
{
"order_id": 2,
"order_number": "ORD202511131400552",
"user_id": 2,
"order_status": "confirmed",
"payment_status": "paid",
"sub_total": "150.00",
"discount_amount": "0.00",
"delivery_charges": "50.00",
"total_amount": "200.00",
"delivery_address_id": 1,
"billing_address_id": 1,
"created_at": "2025-11-13T14:00:55.609107+05:30",
"order_items": [
{
"order_item_id": 2,
"order_id": 2,
"variant_id": 1,
"quantity": 3,
"unit_price": "50.00",
"total_price": "150.00",
"hsn_code": "07020000",
"gst_rate": "0.00",
"gst_amount": "0.00",
"created_at": "2025-11-13T14:00:55.681335+05:30"
}
]
}

### 86️⃣ Update Order Status

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| PUT | `/orders/{order_id}/status` | ✅ Admin Only | Update the status of an order (e.g., pending, processing, shipped, delivered, cancelled) |

**Path Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| order_id | int | Yes | ID of the order to update |

**Request Body (form-data):**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| order_status | string | Yes | New status of the order (valid values: `pending`, `processing`, `shipped`, `delivered`, `cancelled`) |

**Sample Response (200 OK):**
{
"order_id": 2,
"order_number": "ORD202511131400552",
"user_id": 2,
"order_status": "shipped",
"payment_status": "paid",
"sub_total": "150.00",
"discount_amount": "0.00",
"delivery_charges": "50.00",
"total_amount": "200.00",
"delivery_address_id": 1,
"billing_address_id": 1,
"created_at": "2025-11-13T14:00:55.609107+05:30",
"order_items": [
{
"order_item_id": 2,
"order_id": 2,
"variant_id": 1,
"quantity": 3,
"unit_price": "50.00",
"total_price": "150.00",
"hsn_code": "07020000",
"gst_rate": "0.00",
"gst_amount": "0.00",
"created_at": "2025-11-13T14:00:55.681335+05:30"
}
]
}

### 87️⃣ Bulk Update Order Statuses

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/orders/bulk-update-status` | ✅ Admin Only | Bulk update the status of multiple orders at once using a comma-separated list of order IDs |

**Request Body (form-data):**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| order_ids | string | Yes | Comma-separated list of order IDs to update (e.g., `"1,2,3"`) |
| order_status | string | Yes | New status to apply to all specified orders |

**Sample Response (200 OK):**
{
"message": "Successfully updated 2 orders",
"updated_count": 2,
"new_status": "delivered"
}

### 88️⃣ Get Order Statistics for Admin Dashboard

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/orders/statistics/dashboard` | ✅ Admin Only | Retrieve order statistics for the admin dashboard over a specified period (default 30 days) |

**Query Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| days | int | No | Number of days to include in statistics (default: 30) |

**Sample Response (200 OK):**
{
"total_orders": 4,
"orders_by_status": {
"delivered": 2,
"confirmed": 2
},
"total_revenue": 400,
"average_order_value": 1785,
"period_days": 30
}


### 89️⃣ Advanced Order Search

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/orders/search/advanced` | ✅ Admin Only | Search orders with multiple optional filters like order number, user ID, status, and date range |

**Query Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| order_number | string | No | Filter orders by exact or partial order number |
| user_id | int | No | Filter orders placed by a specific user |
| status | string | No | Filter orders by status (e.g., `pending`, `confirmed`, `delivered`, `cancelled`) |
| from_date | string (ISO 8601) | No | Filter orders created on or after this date |
| to_date | string (ISO 8601) | No | Filter orders created on or before this date |

**Sample Request URL:**
[
{
"order_id": 4,
"order_number": "ORD202511140904442",
"user_id": 2,
"order_status": "confirmed",
"payment_status": "paid",
"sub_total": "1560.00",
"discount_amount": "0.00",
"delivery_charges": "0.00",
"total_amount": "1560.00",
"delivery_address_id": 1,
"billing_address_id": 1,
"created_at": "2025-11-14T09:04:44.150702+05:30",
"order_items": [
{
"order_item_id": 6,
"order_id": 4,
"variant_id": 3,
"quantity": 13,
"unit_price": "120.00",
"total_price": "1560.00",
"hsn_code": "08081000",
"gst_rate": "0.00",
"gst_amount": "0.00",
"created_at": "2025-11-14T09:04:44.210973+05:30"
}
]
}
]

### 90️⃣ Create Full Database Backup

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/backup/full` | ✅ Admin Only | Create a full backup of the database using pg_dump, compress it, and save the backup file to a GitHub repository |

**Functionality:**

- Executes a full database dump (SQL format)  
- Compresses the dump file using gzip  
- Uploads the compressed backup file to GitHub repository  
- Returns metadata about the backup file including URLs and sizes  

**Sample Response (200 OK):**
{
"message": "Full database backup created successfully",
"file_url": "https://raw.githubusercontent.com/gtk4130987/grocenow/main/full_backup_20251114_092807.sql.gz",
"filename": "full_backup_20251114_092807.sql.gz",
"file_format": "SQL (gzipped)",
"content_type": "application/gzip",
"original_size_bytes": 91228,
"original_size_readable": "89.09 KB",
"compressed_size_bytes": 16643,
"compressed_size_readable": "16.25 KB",
"compression_ratio": "81.8%",
"backup_type": "full",
"table_count": 22,
"storage_location": "GitHub Repository"
}


### 91️⃣ Create Backup for Selected Tables

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/backup/tables/selected` | ✅ Admin Only | Create a backup for one or more selected tables validated via Enum dropdown. Supports multi-select. |

**Query Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| tables | List[TableEnum] | Yes | List of tables to backup (selected via multi-select dropdown). Enum ensures valid tables |

**Features:**

- Validates tables using Enum for safety  
- Supports backing up single or multiple tables  
- Returns backup file info and details about included dependencies  

**Sample Response (200 OK):**

{
"message": "Backup created successfully for 1 table(s)",
"selected_tables": ["brands"],
"file_url": "https://raw.githubusercontent.com/gtk4130987/grocenow/main/tables_brands_20251114_092828.sql.gz",
"filename": "tables_brands_20251114_092828.sql.gz",
"file_format": "SQL (gzipped)",
"content_type": "application/gzip",
"original_size_bytes": 9591,
"original_size_readable": "9.37 KB",
"compressed_size_bytes": 2948,
"compressed_size_readable": "2.88 KB",
"compression_ratio": "69.3%",
"backup_type": "single_table",
"table_count": 1,
"requested_tables": ["brands"],
"included_tables": ["brands", "products"],
"total_tables_backed_up": 2,
"dependencies": {
"brands": ["products"]
},
"storage_location": "GitHub Repository"
}

### 92️⃣ Restore Selected Tables from Backup

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/restore/tables/selected` | ✅ Admin Only | Restore one or more specific tables from a backup file stored on GitHub |

**Request Body (form-data + query):**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| backup_url | string | Yes | GitHub raw URL of the backup file (.sql.gz) to restore from |
| tables | List[TableEnum] | Yes (Query) | One or more tables to restore, selected via Enum validation |

**Functionality:**

- Validates backup URL and that tables are selected  
- Downloads backup file from the provided GitHub URL  
- Restores only the specified tables from the backup content  
- Logs the operation details and handles errors gracefully  

**Sample Response (200 OK):**
{
"message": "Restore completed for 1 table(s)",
"backup_url": "https://raw.githubusercontent.com/gtk4130987/grocenow/main/tables_brands_20251114_092828.sql.gz",
"selected_tables": [
"brands"
],
"status": "completed"
}













