# Core API Documentation

Concise reference for all core API endpoints. **Base URL:** `/api/auth/`  
**Authentication:** Endpoints below (except register/login) require JWT; send cookies or `Authorization: Bearer <token>`.

---

## Authentication

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/api/auth/register/` | No | Create user. See [core-auth.md](core-auth.md) for payloads. |
| POST | `/api/auth/login/` | No | Login; sets `access_token` and `refresh_token` cookies. |
| POST | `/api/auth/logout/` | Yes | Clear JWT cookies. |

**Login request:** `{"username": "string", "password": "string"}`  
**Login response:** `{"message": "Login successful", "user": {"id", "username", "email", "first_name", "last_name"}}`

---

## Skater Profiles

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/auth/skater-profiles/` | List all skater profiles |
| POST | `/api/auth/skater-profiles/` | Create skater profile |
| GET | `/api/auth/skater-profiles/<uuid:pk>/` | Get one profile |
| PUT | `/api/auth/skater-profiles/<uuid:pk>/` | Full update |
| PATCH | `/api/auth/skater-profiles/<uuid:pk>/` | Partial update |
| DELETE | `/api/auth/skater-profiles/<uuid:pk>/` | Delete profile |

**POST/PUT/PATCH body:**
```json
{
  "user": "uuid | null",
  "name": "string",
  "tagline": "string",
  "bio": "string",
  "profile_image_url": "string",
  "instagram_handle": "string",
  "featured_video_url": "string"
}
```
- Required: `name`, `tagline`, `bio`
- Optional: `user`, `profile_image_url`, `instagram_handle` (max 50), `featured_video_url` (valid URL)

**GET response (single/list item):**
```json
{
  "id": "uuid",
  "user_id": "uuid",
  "name": "string",
  "tagline": "string",
  "bio": "string",
  "profile_image_url": "string",
  "instagram_handle": "string",
  "featured_video_url": "string"
}
```

---

## Sponsors

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/auth/sponsors/` | List all sponsors (ordered by `order`) |
| POST | `/api/auth/sponsors/` | Create sponsor |
| GET | `/api/auth/sponsors/<uuid:pk>/` | Get one sponsor |
| PUT | `/api/auth/sponsors/<uuid:pk>/` | Full update |
| PATCH | `/api/auth/sponsors/<uuid:pk>/` | Partial update |
| DELETE | `/api/auth/sponsors/<uuid:pk>/` | Delete sponsor |

**POST/PUT/PATCH body:**
```json
{
  "name": "string",
  "logo_url": "string",
  "website_url": "string",
  "order": 0
}
```
- Required: `name` (max 100), `logo_url`
- Optional: `website_url` (valid URL), `order` (integer ≥ 0, default 0)

**GET response (single/list item):**
```json
{
  "id": "uuid",
  "name": "string",
  "logo_url": "string",
  "website_url": "string",
  "order": 0
}
```

---

## Status codes

| Code | Meaning |
|------|--------|
| 200 | OK (GET, PUT, PATCH, login) |
| 201 | Created (POST register, POST profile, POST sponsor) |
| 204 | No Content (DELETE) |
| 400 | Bad Request (validation / invalid body) |
| 401 | Unauthorized (invalid or missing auth) |
| 403 | Forbidden (e.g. disabled user) |
| 404 | Not Found (invalid UUID or missing resource) |

---

## Errors

Validation errors return **400** with a JSON object of field names to error messages, e.g.:
```json
{
  "name": ["This field is required."],
  "tagline": ["Tagline must be 255 characters or fewer."]
}
```
Request validation (e.g. body size) may return `{"error": "string"}`.
