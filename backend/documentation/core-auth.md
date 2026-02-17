# Core Authentication API Documentation

## Overview
Authentication endpoints for user registration, login, and logout using JWT token-based authentication with HTTP-only cookies.

**Base URL:** `/api/auth/`

---

## Endpoints

### 1. User Registration

**Endpoint:** `POST /api/auth/register/`

**Description:** Creates a new user account.

**Authentication:** Not required

**Request Body:**
```json
{
  "username": "string",           // Required, min 3 chars, unique
  "password": "string",            // Required, must pass Django validators
  "password_confirm": "string",    // Required, must match password
  "email": "string",               // Required, valid email, unique
  "first_name": "string",          // Required
  "last_name": "string",           // Required
  "middle_name": "string",         // Optional
  "phone_number": "string",        // Optional, 10-15 digits with optional +
  "address": "string",             // Optional
  "city": "string",                // Optional
  "state": "string",               // Optional
  "zip_code": "string",            // Optional
  "country": "string"              // Optional
}
```

**Success Response (201 Created):**
```json
{
  "id": "uuid",
  "username": "john_doe",
  "email": "john@example.com",
  "first_name": "John",
  "last_name": "Doe",
  "middle_name": "",
  "phone_number": "+1234567890",
  "address": "123 Main St",
  "city": "New York",
  "state": "NY",
  "zip_code": "10001",
  "country": "USA"
}
```

**Error Response (400 Bad Request):**
```json
{
  "username": ["A user with this username already exists."],
  "email": ["A user with this email already exists."],
  "password_confirm": ["Password fields didn't match."]
}
```

**Validation Rules:**
- Username: 3-150 characters, unique
- Email: Valid format, case-insensitive unique
- Password: Must pass Django password validators (min 8 chars, not too common, not numeric only)
- Phone: 10-15 digits with optional + prefix
- Passwords must match

---

### 2. User Login

**Endpoint:** `POST /api/auth/login/`

**Description:** Authenticates user and sets JWT tokens as HTTP-only cookies.

**Authentication:** Not required

**Request Body:**
```json
{
  "username": "string",  // Required
  "password": "string"   // Required
}
```

**Success Response (200 OK):**
```json
{
  "message": "Login successful",
  "user": {
    "id": "uuid",
    "username": "john_doe",
    "email": "john@example.com",
    "first_name": "John",
    "last_name": "Doe"
  }
}
```

**Cookies Set:**
- `access_token` - JWT access token (5 minutes, HTTP-only, SameSite=Lax)
- `refresh_token` - JWT refresh token (1 day, HTTP-only, SameSite=Lax)

**Error Responses:**

*400 Bad Request:*
```json
{
  "error": "Username and password are required."
}
```

*401 Unauthorized:*
```json
{
  "error": "Invalid credentials."
}
```

*403 Forbidden:*
```json
{
  "error": "User account is disabled."
}
```

---

### 3. User Logout

**Endpoint:** `POST /api/auth/logout/`

**Description:** Clears JWT authentication cookies.

**Authentication:** Required (JWT token)

**Request Body:** None

**Success Response (200 OK):**
```json
{
  "message": "Logout successful"
}
```

**Cookies Cleared:**
- `access_token`
- `refresh_token`

---

## Authentication Flow

### Initial Login
1. Client sends credentials to `/api/auth/login/`
2. Server validates credentials
3. Server generates JWT tokens
4. Server sets HTTP-only cookies with tokens
5. Client receives user data in response

### Authenticated Requests
1. Client makes request to protected endpoint
2. Browser automatically includes cookies
3. Server validates JWT from `access_token` cookie
4. Server processes request if valid

### Logout
1. Client sends request to `/api/auth/logout/`
2. Server clears authentication cookies
3. Client no longer has valid tokens

---

## JWT Configuration

**Access Token:**
- Lifetime: 5 minutes
- Cookie name: `access_token`
- HTTP-only: Yes
- Secure: No (set to Yes in production with HTTPS)
- SameSite: Lax

**Refresh Token:**
- Lifetime: 1 day
- Cookie name: `refresh_token`
- HTTP-only: Yes
- Secure: No (set to Yes in production with HTTPS)
- SameSite: Lax
- Rotation: Enabled
- Blacklisting: Enabled after rotation

---

## Security Notes

1. **HTTP-only Cookies:** Tokens stored in HTTP-only cookies prevent XSS attacks
2. **SameSite:** Lax policy provides CSRF protection for most requests
3. **Password Hashing:** Passwords are hashed using Django's default PBKDF2 algorithm
4. **Validation:** All inputs are validated before processing
5. **Encrypted Fields:** Sensitive user data (email, phone, address) is encrypted at rest


## Error Codes Summary

| Code | Description |
|------|-------------|
| 200  | Success (Login, Logout) |
| 201  | Created (Registration) |
| 400  | Bad Request (Validation errors, missing fields) |
| 401  | Unauthorized (Invalid credentials) |
| 403  | Forbidden (Account disabled) |
