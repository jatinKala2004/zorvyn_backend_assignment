# Finance Dashboard API Documentation

Base URL: `http://127.0.0.1:5000`

All protected endpoints require this header:
```
Authorization: Bearer <your_token>
```
Get your token from `/auth/login`

---

## Auth

### Register
`POST /auth/register`
```json
{
    "name": "John Doe",
    "email": "john@example.com",
    "password": "secret123",
    "role": "admin"
}
```
Roles: `viewer`, `analyst`, `admin`

### Login
`POST /auth/login`
```json
{
    "email": "john@example.com",
    "password": "secret123"
}
```
Returns `access_token` — use this in all further requests.

---

## Users (Admin only)

### Get all users
`GET /users/`

### Get single user
`GET /users/<id>`

### Update user
`PATCH /users/<id>`
```json
{
    "role": "analyst",
    "is_active": false
}
```

### Delete user
`DELETE /users/<id>`

---

## Financial Records

### Get all records
`GET /financial/records` — All roles

Optional filters:
```
?type=income
?type=expense
?category=salary
?from_date=2026-01-01
?to_date=2026-04-30
?page=1
?per_page=10
```

### Get single record
`GET /financial/records/<id>` — All roles

### Create record (Admin only)
`POST /financial/records`
```json
{
    "amount": 5000,
    "type": "income",
    "category": "salary",
    "date": "2026-04-01",
    "notes": "Monthly salary"
}
```
Types: `income` or `expense`
Date format: `YYYY-MM-DD`

### Update record (Admin only)
`PUT /financial/records/<id>`
```json
{
    "amount": 6000,
    "notes": "Updated salary"
}
```

### Delete record (Admin only)
`DELETE /financial/records/<id>`

Note: Records are soft deleted — they remain in the database but are hidden from all API responses.

---

## Dashboard (Admin and Analyst only)

### Summary
`GET /financial/dashboard/summary`

Returns:
- Total income
- Total expenses
- Net balance
- Category wise totals
- Recent 5 activities

### Monthly Trends
`GET /financial/dashboard/trends`

Returns income and expense totals grouped by month.

---

## Error Responses

| Status | Meaning |
|--------|---------|
| 400 | Bad request / missing fields |
| 401 | Invalid or missing token |
| 403 | Access denied / wrong role |
| 404 | Record or user not found |
| 409 | Email already registered |