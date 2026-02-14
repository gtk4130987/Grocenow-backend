# GroceryPlatform API Documentation

**Version:** 1.0.0

**Generated on:** 2025-11-12 02:31:42


---
Grocery E-commerce Platform with RBAC, WebSocket & AI Recommendations
---


## `/api/v1/auth/signup`

### POST: Signup

**Description:** 

**Tags:** Authentication


**Request Body Example:**


**Responses:**

- `201` — Successful Response

- `422` — Validation Error


---


## `/api/v1/auth/forget-password`

### POST: Forget Password

**Description:** Send OTP to registered email for password reset.

**Tags:** Authentication


**Request Body Example:**


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/auth/reset-password`

### POST: Reset Password

**Description:** Reset password using OTP.

**Tags:** Authentication


**Request Body Example:**


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/auth/login`

### POST: Login

**Description:** Form-based login endpoint.

**Tags:** Authentication


**Request Body Example:**


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/auth/refresh`

### POST: Refresh Token Route

**Description:** 

**Tags:** Authentication


**Parameters:**

- `refresh_token` (cookie) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/auth/logout`

### POST: Logout

**Description:** Logout endpoint (single device).

**Tags:** Authentication


**Parameters:**

- `refresh_token` (cookie) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/auth/logout-all`

### POST: Logout All Devices

**Description:** Logout from all devices.

**Tags:** Authentication


**Responses:**

- `200` — Successful Response


---


## `/api/v1/auth/me`

### GET: Read Users Me

**Description:** Get current user profile.

**Tags:** Authentication


**Responses:**

- `200` — Successful Response


---


## `/api/v1/auth/sessions`

### GET: Get Active Sessions

**Description:** Get all active sessions/devices for current user.

**Tags:** Authentication


**Responses:**

- `200` — Successful Response


---


## `/api/v1/auth/verify-token`

### POST: Verify Token

**Description:** Verify if access token is valid and not revoked.

**Tags:** Authentication


**Responses:**

- `200` — Successful Response


---


## `/api/v1/admin/users`

### GET: List All Users

**Description:** List all users (Admin only).

**Tags:** Admin - User Management


**Parameters:**

- `skip` (query) — 

- `limit` (query) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/admin/users/{user_id}`

### GET: Get User Details

**Description:** Get user details by ID (Admin only).

**Tags:** Admin - User Management


**Parameters:**

- `user_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---

### PUT: Admin Update User

**Description:** Update any user's profile (Admin only) - Form fields with optional file upload. Only provided fields will be updated.

**Tags:** Admin - User Management


**Parameters:**

- `user_id` (path) — 


**Request Body Example:**


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---

### DELETE: Admin Delete User

**Description:** Permanently delete user (Admin only).

**Tags:** Admin - User Management


**Parameters:**

- `user_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/admin/users/{user_id}/deactivate`

### POST: Admin Deactivate User

**Description:** Deactivate user account (Admin only).

**Tags:** Admin - User Management


**Parameters:**

- `user_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/admin/users/{user_id}/activate`

### POST: Admin Activate User

**Description:** Activate user account (Admin only).

**Tags:** Admin - User Management


**Parameters:**

- `user_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/admin/roles`

### GET: List All Roles

**Description:** Get all roles (Admin only).

**Tags:** Admin - User Management


**Responses:**

- `200` — Successful Response


---

### POST: Create New Role

**Description:** Create new role (Admin only) - Form fields.

**Tags:** Admin - User Management


**Request Body Example:**


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/admin/users/{user_id}/roles`

### GET: Get User Roles

**Description:** Get all roles assigned to user (Admin only).

**Tags:** Admin - User Management


**Parameters:**

- `user_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/admin/users/{user_id}/roles/{role_id}`

### POST: Assign Role To User

**Description:** Assign role to user (Admin only).

**Tags:** Admin - User Management


**Parameters:**

- `user_id` (path) — 

- `role_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---

### DELETE: Remove Role From User

**Description:** Remove role from user (Admin only).

**Tags:** Admin - User Management


**Parameters:**

- `user_id` (path) — 

- `role_id` (path) — 


**Responses:**

- `204` — Successful Response

- `422` — Validation Error


---


## `/api/v1/admin/roles/{role_id}`

### DELETE: Delete Role

**Description:** Delete role permanently (Admin only). Warning: This will remove all role assignments.

**Tags:** Admin - User Management


**Parameters:**

- `role_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/admin/scopes`

### GET: List All Scopes

**Description:** Get all scopes/permissions (Admin only).

**Tags:** Admin - User Management


**Responses:**

- `200` — Successful Response


---

### POST: Create New Scope

**Description:** Create new scope/permission (Admin only) - Form fields.

**Tags:** Admin - User Management


**Request Body Example:**


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/admin/roles/{role_id}/scopes`

### GET: Get Role Scopes

**Description:** Get all scopes assigned to role (Admin only).

**Tags:** Admin - User Management


**Parameters:**

- `role_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/admin/roles/{role_id}/scopes/{scope_id}`

### POST: Assign Scope To Role

**Description:** Assign scope to role (Admin only).

**Tags:** Admin - User Management


**Parameters:**

- `role_id` (path) — 

- `scope_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---

### DELETE: Remove Scope From Role

**Description:** Remove scope from role (Admin only).

**Tags:** Admin - User Management


**Parameters:**

- `role_id` (path) — 

- `scope_id` (path) — 


**Responses:**

- `204` — Successful Response

- `422` — Validation Error


---


## `/api/v1/admin/scopes/{scope_id}`

### DELETE: Delete Scope

**Description:** Delete scope permanently (Admin only). Warning: This will remove all scope assignments.

**Tags:** Admin - User Management


**Parameters:**

- `scope_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/user/profile/me`

### GET: Get My Profile

**Description:** Get current user profile.

**Tags:** User - Profile


**Responses:**

- `200` — Successful Response


---

### PUT: Update My Profile

**Description:** Update current user profile - Form input with optional file upload.

**Tags:** User - Profile


**Request Body Example:**


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/user/addresses`

### GET: Get My Addresses

**Description:** Get all addresses for current user.

**Tags:** User - Address


**Responses:**

- `200` — Successful Response


---

### POST: Create My Address

**Description:** Create new address for current user - Form fields.

**Tags:** User - Address


**Request Body Example:**


**Responses:**

- `201` — Successful Response

- `422` — Validation Error


---


## `/api/v1/user/addresses/{address_id}`

### PUT: Update My Address

**Description:** Update existing address - Form fields.

**Tags:** User - Address


**Parameters:**

- `address_id` (path) — 


**Request Body Example:**


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---

### DELETE: Delete My Address

**Description:** Delete address.

**Tags:** User - Address


**Parameters:**

- `address_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/user/addresses/{address_id}/set-default`

### POST: Set Address As Default

**Description:** Set address as default.

**Tags:** User - Address


**Parameters:**

- `address_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/admin/product/categories`

### POST: Create Category

**Description:** Create category with optional image upload.

**Tags:** Products - Admin


**Request Body Example:**


**Responses:**

- `201` — Successful Response

- `422` — Validation Error


---

### GET: List Categories

**Description:** List all active categories.

**Tags:** Products - Admin


**Parameters:**

- `skip` (query) — 

- `limit` (query) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/admin/product/categories/{category_id}`

### GET: Get Category

**Description:** Get category by ID.

**Tags:** Products - Admin


**Parameters:**

- `category_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---

### PUT: Update Category

**Description:** Update category with optional image replacement.

**Tags:** Products - Admin


**Parameters:**

- `category_id` (path) — 


**Request Body Example:**


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---

### DELETE: Delete Category

**Description:** Delete category and its image.

**Tags:** Products - Admin


**Parameters:**

- `category_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/admin/product/subcategories`

### POST: Create Subcategory

**Description:** Create subcategory with optional image upload.

**Tags:** Products - Admin


**Request Body Example:**


**Responses:**

- `201` — Successful Response

- `422` — Validation Error


---


## `/api/v1/admin/product/categories/{category_id}/subcategories`

### GET: List Subcategories By Category

**Description:** List all subcategories for a category.

**Tags:** Products - Admin


**Parameters:**

- `category_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/admin/product/subcategories/{subcategory_id}`

### GET: Get Subcategory

**Description:** Get subcategory by ID.

**Tags:** Products - Admin


**Parameters:**

- `subcategory_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---

### PUT: Update Subcategory

**Description:** Update subcategory with optional image replacement.

**Tags:** Products - Admin


**Parameters:**

- `subcategory_id` (path) — 


**Request Body Example:**


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---

### DELETE: Delete Subcategory

**Description:** Delete subcategory and its image.

**Tags:** Products - Admin


**Parameters:**

- `subcategory_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/admin/product/brands`

### POST: Create Brand

**Description:** Create brand with optional logo upload.

**Tags:** Products - Admin


**Request Body Example:**


**Responses:**

- `201` — Successful Response

- `422` — Validation Error


---

### GET: List Brands

**Description:** List all active brands.

**Tags:** Products - Admin


**Parameters:**

- `skip` (query) — 

- `limit` (query) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/admin/product/brands/{brand_id}`

### GET: Get Brand

**Description:** Get brand by ID.

**Tags:** Products - Admin


**Parameters:**

- `brand_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---

### PUT: Update Brand

**Description:** Update brand with optional logo replacement.

**Tags:** Products - Admin


**Parameters:**

- `brand_id` (path) — 


**Request Body Example:**


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---

### DELETE: Delete Brand

**Description:** Delete brand and its logo.

**Tags:** Products - Admin


**Parameters:**

- `brand_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/admin/product/products`

### POST: Create Product

**Description:** Create product with optional images.

**Tags:** Products - Admin


**Request Body Example:**


**Responses:**

- `201` — Successful Response

- `422` — Validation Error


---

### GET: List Products

**Description:** List all active products.

**Tags:** Products - Admin


**Parameters:**

- `skip` (query) — 

- `limit` (query) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/admin/product/products/{product_id}`

### GET: Get Product

**Description:** Get product by ID with variants and images.

**Tags:** Products - Admin


**Parameters:**

- `product_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---

### PUT: Update Product

**Description:** Update product with optional additional images.

**Tags:** Products - Admin


**Parameters:**

- `product_id` (path) — 


**Request Body Example:**


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---

### DELETE: Delete Product

**Description:** Delete product and all its images.

**Tags:** Products - Admin


**Parameters:**

- `product_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/admin/product/products/{product_id}/variants`

### POST: Create Variant

**Description:** Create product variant.

**Tags:** Products - Admin


**Parameters:**

- `product_id` (path) — 


**Request Body Example:**


**Responses:**

- `201` — Successful Response

- `422` — Validation Error


---


## `/api/v1/admin/product/variants/{variant_id}`

### PUT: Update Variant

**Description:** Update product variant.

**Tags:** Products - Admin


**Parameters:**

- `variant_id` (path) — 


**Request Body Example:**


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---

### DELETE: Delete Variant

**Description:** Delete product variant.

**Tags:** Products - Admin


**Parameters:**

- `variant_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/admin/product/images/{image_id}`

### DELETE: Delete Product Image

**Description:** Delete product image.

**Tags:** Products - Admin


**Parameters:**

- `image_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/products/categories`

### GET: Browse Categories

**Description:** Browse all active categories with images (Public).

Returns categories with GitHub images.

**Tags:** Products - User


**Parameters:**

- `skip` (query) — 

- `limit` (query) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/products/categories/{category_id}`

### GET: Get Category Details

**Description:** Get category details with image (Public).

**Tags:** Products - User


**Parameters:**

- `category_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/products/categories/{category_id}/products`

### GET: Get Products By Category

**Description:** Get all products in a category (Public).

**Returns products with variants and images from GitHub.**

**Sort Options:**
- price_asc: Low to high price
- price_desc: High to low price
- name_asc: A-Z
- name_desc: Z-A
- newest: Recently added (default)

**Tags:** Products - User


**Parameters:**

- `category_id` (path) — 

- `skip` (query) — 

- `limit` (query) — 

- `sort_by` (query) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/products/subcategories`

### GET: Browse Subcategories

**Description:** Browse subcategories with images (Public).

Optionally filter by category_id.

**Tags:** Products - User


**Parameters:**

- `category_id` (query) — 

- `skip` (query) — 

- `limit` (query) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/products/subcategories/{subcategory_id}`

### GET: Get Subcategory Details

**Description:** Get subcategory details with image (Public).

**Tags:** Products - User


**Parameters:**

- `subcategory_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/products/subcategories/{subcategory_id}/products`

### GET: Get Products By Subcategory

**Description:** Get all products in a subcategory (Public).

**Returns products with variants and images.**

**Tags:** Products - User


**Parameters:**

- `subcategory_id` (path) — 

- `skip` (query) — 

- `limit` (query) — 

- `sort_by` (query) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/products/brands`

### GET: Browse Brands

**Description:** Browse all brands with logos (Public).

Returns brands with GitHub logo URLs.

**Tags:** Products - User


**Parameters:**

- `skip` (query) — 

- `limit` (query) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/products/brands/{brand_id}`

### GET: Get Brand Details

**Description:** Get brand details with logo (Public).

**Tags:** Products - User


**Parameters:**

- `brand_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/products/brands/{brand_id}/products`

### GET: Get Products By Brand

**Description:** Get all products of a brand (Public).

**Returns products with variants and images.**

**Tags:** Products - User


**Parameters:**

- `brand_id` (path) — 

- `skip` (query) — 

- `limit` (query) — 

- `sort_by` (query) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/products/products/{product_id}`

### GET: Get Product Details

**Description:** Get detailed product info with variants and all images (Public).

**Returns:**
- Product details
- All variants with prices
- All images from GitHub

**Tags:** Products - User


**Parameters:**

- `product_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/products/products/{product_id}/images`

### GET: Get Product Images

**Description:** Get all images for a product (Public).

Returns GitHub URLs for all product images.

**Tags:** Products - User


**Parameters:**

- `product_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/products/products/{product_id}/variants`

### GET: Get Product Variants

**Description:** Get all variants for a product (Public).

**Tags:** Products - User


**Parameters:**

- `product_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/products/products`

### GET: Search Products

**Description:** Search and filter products (Public).

**Filters:**
- category_id: Filter by category
- subcategory_id: Filter by subcategory
- brand_id: Filter by brand
- search: Search in name/description
- min_price/max_price: Price range
- sort_by: Sorting option

**Returns products with variants and images.**

**Tags:** Products - User


**Parameters:**

- `skip` (query) — 

- `limit` (query) — 

- `category_id` (query) — 

- `subcategory_id` (query) — 

- `brand_id` (query) — 

- `search` (query) — 

- `min_price` (query) — 

- `max_price` (query) — 

- `sort_by` (query) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/products/search/suggestions`

### GET: Get Search Suggestions

**Description:** Get search suggestions/autocomplete (Public).

Returns product names matching the query.

**Tags:** Products - User


**Parameters:**

- `q` (query) — 

- `limit` (query) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/user/cart/cart-groups`

### GET: List Cart Groups

**Description:** List all cart groups for current user.

**Tags:** Cart - User


**Responses:**

- `200` — Successful Response


---

### POST: Create Cart Group

**Description:** Create a new cart group - Form input.

**Tags:** Cart - User


**Request Body Example:**


**Responses:**

- `201` — Successful Response

- `422` — Validation Error


---


## `/api/v1/user/cart/cart-groups/{cart_group_id}`

### PUT: Update Cart Group

**Description:** Update cart group name - Form input.

**Tags:** Cart - User


**Parameters:**

- `cart_group_id` (path) — 


**Request Body Example:**


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---

### DELETE: Delete Cart Group

**Description:** Delete cart group.

**Tags:** Cart - User


**Parameters:**

- `cart_group_id` (path) — 


**Responses:**

- `204` — Successful Response

- `422` — Validation Error


---


## `/api/v1/user/cart/cart-groups/{cart_group_id}/clear`

### DELETE: Clear Cart Group

**Description:** Clear all items from cart group.

**Tags:** Cart - User


**Parameters:**

- `cart_group_id` (path) — 


**Responses:**

- `204` — Successful Response

- `422` — Validation Error


---


## `/api/v1/user/cart/cart-groups/{cart_group_id}/duplicate`

### POST: Duplicate Cart Group

**Description:** Duplicate a cart group with all its items (keeps same name and all properties).

**Tags:** Cart - User


**Parameters:**

- `cart_group_id` (path) — 


**Responses:**

- `201` — Successful Response

- `422` — Validation Error


---


## `/api/v1/user/cart/cart-groups/{cart_group_id}/items`

### POST: Add Cart Item

**Description:** Add item to cart - Form input.

**Tags:** Cart - User


**Parameters:**

- `cart_group_id` (path) — 


**Request Body Example:**


**Responses:**

- `201` — Successful Response

- `422` — Validation Error


---

### GET: List Cart Items

**Description:** List all items in cart group.

**Tags:** Cart - User


**Parameters:**

- `cart_group_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/user/cart/cart-items/{cart_item_id}`

### PUT: Update Cart Item

**Description:** Update cart item quantity - Form input.

**Tags:** Cart - User


**Parameters:**

- `cart_item_id` (path) — 


**Request Body Example:**


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---

### DELETE: Delete Cart Item

**Description:** Delete item from cart.

**Tags:** Cart - User


**Parameters:**

- `cart_item_id` (path) — 


**Responses:**

- `204` — Successful Response

- `422` — Validation Error


---


## `/api/v1/user/cart/cart-groups/{cart_group_id}/total-products`

### GET: Total Products In Cart

**Description:** Get total number of products in cart group.

**Tags:** Cart - User


**Parameters:**

- `cart_group_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/user/cart/cart-groups/{cart_group_id}/total-revenue`

### GET: Total Revenue In Cart

**Description:** Get total revenue (cart value) for cart group.

**Tags:** Cart - User


**Parameters:**

- `cart_group_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/user/wishlist/wishlist-groups`

### GET: List Wishlist Groups

**Description:** List all wishlist groups for current user.

**Tags:** Wishlist - User


**Responses:**

- `200` — Successful Response


---

### POST: Create Wishlist Group

**Description:** Create a new wishlist group - Form input.

**Tags:** Wishlist - User


**Request Body Example:**


**Responses:**

- `201` — Successful Response

- `422` — Validation Error


---


## `/api/v1/user/wishlist/wishlist-groups/{wishlist_group_id}`

### PUT: Update Wishlist Group

**Description:** Update wishlist group - Form input.

**Tags:** Wishlist - User


**Parameters:**

- `wishlist_group_id` (path) — 


**Request Body Example:**


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---

### DELETE: Delete Wishlist Group

**Description:** Delete wishlist group.

**Tags:** Wishlist - User


**Parameters:**

- `wishlist_group_id` (path) — 


**Responses:**

- `204` — Successful Response

- `422` — Validation Error


---


## `/api/v1/user/wishlist/wishlist-groups/{wishlist_group_id}/items`

### POST: Add To Wishlist

**Description:** Add item to wishlist - Form input.

**Tags:** Wishlist - User


**Parameters:**

- `wishlist_group_id` (path) — 


**Request Body Example:**


**Responses:**

- `201` — Successful Response

- `422` — Validation Error


---

### GET: Get Wishlist Items

**Description:** Get all items in wishlist group.

**Tags:** Wishlist - User


**Parameters:**

- `wishlist_group_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/user/wishlist/wishlist-items/{wishlist_item_id}`

### DELETE: Remove From Wishlist

**Description:** Remove item from wishlist.

**Tags:** Wishlist - User


**Parameters:**

- `wishlist_item_id` (path) — 


**Responses:**

- `204` — Successful Response

- `422` — Validation Error


---


## `/api/v1/user/wishlist/wishlist-groups/{wishlist_group_id}/clear`

### DELETE: Clear Wishlist Group

**Description:** Clear all items from wishlist group.

**Tags:** Wishlist - User


**Parameters:**

- `wishlist_group_id` (path) — 


**Responses:**

- `204` — Successful Response

- `422` — Validation Error


---


## `/api/v1/user/wishlist/wishlist-groups/{wishlist_group_id}/duplicate`

### POST: Duplicate Wishlist Group

**Description:** Duplicate a wishlist group with all its items (keeps same name).

**Tags:** Wishlist - User


**Parameters:**

- `wishlist_group_id` (path) — 


**Responses:**

- `201` — Successful Response

- `422` — Validation Error


---


## `/api/v1/user/recommendations/recommendations`

### POST: Get Personalized Recommendations

**Description:** Get AI-powered recommendations based on user's ENTIRE cart and wishlist.
Automatically fetches all cart and wishlist items from ALL groups.

**Returns empty list if cart & wishlist are empty.**

**Tags:** User - AI Recommendations


**Request Body Example:**


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/admin/orders/orders`

### GET: List All Orders

**Description:** List all orders with optional status filter.

**Tags:** Order - Admin


**Parameters:**

- `skip` (query) — 

- `limit` (query) — 

- `order_status` (query) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/admin/orders/orders/{order_id}`

### GET: Get Order

**Description:** Get order by ID.

**Tags:** Order - Admin


**Parameters:**

- `order_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/admin/orders/orders/{order_id}/status`

### PUT: Update Order Status

**Description:** Update order status - Form input.

**Tags:** Order - Admin


**Parameters:**

- `order_id` (path) — 


**Request Body Example:**


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/admin/orders/orders/bulk-update-status`

### POST: Bulk Update Status

**Description:** Bulk update order statuses - Form input.

**Tags:** Order - Admin


**Request Body Example:**


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/admin/orders/orders/{order_id}/cancel`

### POST: Cancel Order

**Description:** Cancel an order and restore stock - Form input.

**Tags:** Order - Admin


**Parameters:**

- `order_id` (path) — 


**Request Body Example:**


**Responses:**

- `200` — Successful Response

- `422` — Validation Error



## `/api/v1/admin/orders/orders/search/advanced`

### GET: Search Orders

**Description:** Advanced order search with multiple filters.

**Tags:** Order - Admin


**Parameters:**

- `order_number` (query) — 

- `user_id` (query) — 

- `status` (query) — 

- `from_date` (query) — 

- `to_date` (query) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/user/orders/orders`

### GET: List My Orders

**Description:** List all my orders with optional status filter.

**Tags:** Order - User


**Parameters:**

- `skip` (query) — 

- `limit` (query) — 

- `order_status` (query) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/user/orders/orders/{order_id}`

### GET: Get My Order

**Description:** Get specific order by ID.

**Tags:** Order - User


**Parameters:**

- `order_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/user/orders/orders/{order_id}/cancel`

### POST: Cancel My Order

**Description:** Cancel my order - Form input.

**Tags:** Order - User


**Parameters:**

- `order_id` (path) — 


**Request Body Example:**


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/user/orders/orders/{order_id}/track`

### GET: Track Order

**Description:** Track order status and history.

**Tags:** Order - User


**Parameters:**

- `order_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/user/orders/orders/{order_id}/reorder`

### POST: Reorder

**Description:** Add all items from previous order to cart.

**Tags:** Order - User


**Parameters:**

- `order_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/user/orders/orders/{order_id}/invoice/download`

### GET: Download Invoice

**Description:** Download order invoice as PDF.

**Tags:** Order - User


**Parameters:**

- `order_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/user/orders/orders/{order_id}/invoice/view`

### GET: View Invoice

**Description:** View invoice details (JSON format).

**Tags:** Order - User


**Parameters:**

- `order_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/user/orders/orders/statistics/summary`

### GET: My Order Statistics

**Description:** Get my order statistics.

**Tags:** Order - User


**Responses:**

- `200` — Successful Response


---


## `/api/v1/user/orders/orders/recent/list`

### GET: Recent Orders

**Description:** Get recent orders.

**Tags:** Order - User


**Parameters:**

- `limit` (query) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/user/payment/payments/create_from_cart`

### POST: Create Order And Payment

**Description:** Create order and initiate payment from cart - Form input with dropdown.

**Tags:** Payments


**Request Body Example:**


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/user/payment/payments/{payment_id}/confirm`

### POST: Confirm Payment

**Description:** Confirm payment after gateway success - Form input.

**Tags:** Payments


**Parameters:**

- `payment_id` (path) — 


**Request Body Example:**


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/admin/backup/tables/list`

### GET: List All Tables

**Description:** Get list of all tables from SQLAlchemy metadata.

**Tags:** Admin - Backup & Restore


**Responses:**

- `200` — Successful Response


---


## `/api/v1/admin/backup/tables/info`

### GET: Get Tables Info

**Description:** Get detailed information about all tables.

**Tags:** Admin - Backup & Restore


**Responses:**

- `200` — Successful Response


---


## `/api/v1/admin/backup/full`

### POST: Create Full Database Backup

**Description:** Create full database backup using pg_dump and save to GitHub.

**Tags:** Admin - Backup & Restore


**Responses:**

- `200` — Successful Response


---


## `/api/v1/admin/backup/tables/selected`

### POST: Create Selected Tables Backup

**Description:** Create backup of selected tables using Enum dropdown.

Features:
- Multi-select dropdown with all available tables
- Select single table or multiple tables at once
- Tables are validated automatically via Enum

**Tags:** Admin - Backup & Restore


**Parameters:**

- `tables` (query) — Select one or more tables from dropdown (multi-select enabled)


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/admin/restore/full`

### POST: Restore Full Database

**Description:** Restore full database from GitHub backup using pg_restore.

**Tags:** Admin - Backup & Restore


**Request Body Example:**


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/admin/restore/tables/selected`

### POST: Restore Selected Tables

**Description:** Restore specific tables from GitHub backup.

**Tags:** Admin - Backup & Restore


**Parameters:**

- `tables` (query) — Select one or more tables to restore from backup


**Request Body Example:**


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/admin/analytics/dashboard-stats`

### GET: Get Dashboard Stats

**Description:** Get dashboard statistics - PUBLIC

**Tags:** Admin - Analytics


**Responses:**

- `200` — Successful Response


---


## `/api/v1/admin/analytics/category-distribution`

### GET: Get Category Distribution

**Description:** Get product distribution by category - PUBLIC

**Tags:** Admin - Analytics


**Responses:**

- `200` — Successful Response


---


## `/api/v1/admin/analytics/monthly-revenue`

### GET: Get Monthly Revenue

**Description:** Get revenue for last 6 months - PUBLIC

**Tags:** Admin - Analytics


**Responses:**

- `200` — Successful Response


---


## `/api/v1/admin/analytics/top-products`

### GET: Get Top Products

**Description:** Get top selling products - PUBLIC

**Tags:** Admin - Analytics


**Parameters:**

- `limit` (query) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/api/v1/admin/analytics/user-activity`

### GET: Get User Activity

**Description:** Get user activity by hour - PUBLIC

**Tags:** Admin - Analytics


**Responses:**

- `200` — Successful Response


---


## `/api/v1/admin/analytics/recent-orders`

### GET: Get Recent Orders

**Description:** Get recent orders - PUBLIC

**Tags:** Admin - Analytics


**Parameters:**

- `limit` (query) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error



## `/pages/admin/reports`

### GET: Admin Reports

**Description:** 

**Tags:** Pages - HTML


**Responses:**

- `200` — Successful Response


---


## `/pages/user/select`

### GET: User Select

**Description:** User selection page - EXCLUDE admin users

**Tags:** Pages - HTML


**Responses:**

- `200` — Successful Response


---


## `/pages/user/home/{user_id}`

### GET: User Home

**Description:** User home page with real user data

**Tags:** Pages - HTML


**Parameters:**

- `user_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/pages/user/notifications/{user_id}`

### GET: User Notifications

**Description:** 

**Tags:** Pages - HTML


**Parameters:**

- `user_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/pages/user/{user_id}/cart-wishlist`

### GET: Get User Cart Wishlist

**Description:** Get user's cart and wishlist items for recommendations

**Tags:** Pages - HTML


**Parameters:**

- `user_id` (path) — 


**Responses:**

- `200` — Successful Response

- `422` — Validation Error


---


## `/`

### GET: Read Root

**Description:** 

**Tags:** 


**Responses:**

- `200` — Successful Response


---


## `/health`

### GET: Health Check

**Description:** 

**Tags:** 


**Responses:**

- `200` — Successful Response


---
