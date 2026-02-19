# Booking API Documentation

Concise reference for booking endpoints. **Base URL:** `/api/bookings/`  
**Authentication:** Public endpoints (no auth required) unless specified.

---

## Public Endpoints

### Get Available Services & Slots

**Endpoint:** `GET /api/bookings/`

**Description:** Returns all active services and unreserved future time slots for booking form.

**Authentication:** Not required

**Response (200 OK):**
```json
{
  "services": [
    {
      "id": "uuid",
      "title": "Flatground Basics",
      "price_cash": "50",
      "duration_minutes": "60",
      "description": "Learn the fundamentals..."
    }
  ],
  "available_slots": [
    {
      "id": "uuid",
      "start_time": "2026-02-20T10:00:00Z",
      "end_time": "2026-02-20T11:00:00Z",
      "location": "Local Park",
      "is_reserved": false,
      "is_available": true
    }
  ]
}
```

---

### Create Booking

**Endpoint:** `POST /api/bookings/`

**Description:** Submit a booking request. Locks the slot upon successful validation.

**Authentication:** Not required

**Request Body:**
```json
{
  "service": "uuid",
  "slot": "uuid",
  "customer_name": "string",
  "customer_phone": "string",
  "customer_email": "string",
  "status": "PENDING"
}
```

**Required Fields:**
- `service` - UUID of service
- `slot` - UUID of time slot
- `customer_name` - Customer's full name
- `customer_phone` - 10-15 digits, optional + prefix
- `customer_email` - Valid email address

**Optional Fields:**
- `status` - Default: `"PENDING"`. Options: `PENDING`, `CONFIRMED`, `COMPLETED`, `CANCELLED`

**Success Response (201 Created):**
```json
{
  "message": "Request received! See you at the park."
}
```

**Error Response (400 Bad Request):**
```json
{
  "slot": ["This time slot is already booked."],
  "customer_email": ["Enter a valid email address."],
  "customer_phone": ["Phone number must contain 10-15 digits and can start with +."]
}
```

**Validation Rules:**
- Slot must not be already booked
- Slot must be in the future
- Email must be valid format
- Phone: 10-15 digits with optional + prefix

---

## Admin Endpoints

### Bulk Generate Time Slots

**Endpoint:** `POST /api/bookings/bulk-generate/`

**Description:** Admin-only utility to create multiple time slots at once.

**Authentication:** Required (Admin only)

**Request Body:**
```json
{
  "start_date": "2026-02-20",
  "end_date": "2026-03-20",
  "day_of_week": 0,
  "start_time": "10:00:00",
  "end_time": "18:00:00",
  "location": "Local Park"
}
```

**Fields:**
- `start_date` - ISO date format (YYYY-MM-DD)
- `end_date` - ISO date format (YYYY-MM-DD)
- `day_of_week` - Integer 0-6 (0=Monday, 6=Sunday)
- `start_time` - ISO time format (HH:MM:SS)
- `end_time` - ISO time format (HH:MM:SS)
- `location` - Optional, defaults to "Local Park"

**Success Response (201 Created):**
```json
{
  "message": "Success! Created 5 slots."
}
```

**Error Response (400 Bad Request):**
```json
{
  "error": "Invalid data format: ..."
}
```

---

## Data Models

### Service
- `id` - UUID
- `title` - String (max 100 chars)
- `price_cash` - Encrypted string (numeric)
- `duration_minutes` - Encrypted string (positive integer)
- `description` - Encrypted string
- `is_active` - Boolean (filtered in GET)

### TimeSlot
- `id` - UUID
- `start_time` - DateTime (ISO format)
- `end_time` - DateTime (must be after start_time)
- `location` - Encrypted string (default: "Local Park")
- `is_reserved` - Boolean
- `is_available` - Computed (not reserved & future)

### Booking
- `id` - UUID
- `service` - ForeignKey to Service
- `slot` - OneToOneField to TimeSlot
- `customer_name` - Encrypted string
- `customer_phone` - Encrypted string
- `customer_email` - Encrypted string
- `status` - Choice: PENDING, CONFIRMED, COMPLETED, CANCELLED
- `created_at` - DateTime (auto)

---

## Status Codes

| Code | Meaning |
|------|---------|
| 200 | OK (GET) |
| 201 | Created (POST) |
| 400 | Bad Request (validation errors) |
| 401 | Unauthorized (admin endpoint) |
| 403 | Forbidden (not admin) |

---

## Notes

- **Encryption:** Customer data (name, phone, email) and service pricing are encrypted at rest
- **Slot Locking:** Creating a booking automatically reserves the time slot
- **Past Slots:** Cannot book slots that have already started
- **Duplicate Prevention:** System prevents double-booking of the same slot
