# Finance Dashboard Backend

A backend system for a finance dashboard built with Flask, PostgreSQL, and JWT authentication.
The system supports role-based access control, financial record management, and dashboard analytics.

---

## Tech Stack

| Layer          | Technology              |
|----------------|-------------------------|
| Framework      | Flask (Python)          |
| Database       | PostgreSQL              |
| ORM            | SQLAlchemy              |
| Authentication | JWT (flask-jwt-extended)|
| Migrations     | Flask-Migrate (Alembic) |
| Password Hash  | Werkzeug Security       |

---

## Project Structure

```
finance-dashboard/
├── app/
│   ├── __init__.py              # App factory, extension setup, blueprint registration
│   ├── models/
│   │   ├── __init__.py
│   │   ├── user.py              # User model with role and status
│   │   └── financial.py         # Financial record model
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── auth.py              # Register and login endpoints
│   │   ├── users.py             # User management endpoints
│   │   └── financial.py         # Financial records and dashboard endpoints
│   ├── services/
│   │   ├── __init__.py
│   │   ├── auth_service.py      # Registration and login logic
│   │   ├── user_service.py      # User CRUD logic
│   │   └── financial_service.py # Financial records and analytics logic
│   └── middleware/
│       ├── __init__.py
│       └── auth_middleware.py   # JWT verification and role-based access decorators
├── .env                         # Environment variables (not committed to Git)
├── .gitignore
├── config.py                    # App configuration loaded from .env
├── requirements.txt             # Python dependencies
├── run.py                       # Entry point
└── README.md
```

---

## Setup Instructions

### 1. Clone the repository and navigate into the project

```bash
cd finance-dashboard
```

### 2. Create and activate a virtual environment

```bash
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Mac/Linux
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up PostgreSQL

Make sure PostgreSQL is running locally. Create a database:

```sql
CREATE DATABASE finance_dashboard;
```

### 5. Configure environment variables

Create a `.env` file in the root of the project:

```
DATABASE_URL=postgresql+psycopg2://postgres:yourpassword@localhost:5432/finance_dashboard
JWT_SECRET_KEY=your_secret_key_here
```

### 6. Run the server

```bash
python run.py
```

The server will start at `http://127.0.0.1:5000`
Database tables are created automatically on first run.

---

## Roles and Permissions

The system defines three roles with different levels of access:

| Permission                        | Viewer | Analyst | Admin |
|-----------------------------------|--------|---------|-------|
| View financial records            | ✅     | ✅      | ✅    |
| Create / Edit / Delete records    | ❌     | ❌      | ✅    |
| Access dashboard summary          | ❌     | ✅      | ✅    |
| Access monthly trends             | ❌     | ✅      | ✅    |
| Manage users                      | ❌     | ❌      | ✅    |

---

## API Endpoints

### Authentication

| Method | Endpoint          | Access | Description          |
|--------|-------------------|--------|----------------------|
| POST   | `/auth/register`  | Public | Register a new user  |
| POST   | `/auth/login`     | Public | Login and get JWT    |

#### Register Example
```json
POST /auth/register
{
    "name": "John Doe",
    "email": "john@example.com",
    "password": "secret123",
    "role": "admin"
}
```

#### Login Example
```json
POST /auth/login
{
    "email": "john@example.com",
    "password": "secret123"
}
```

---

### User Management (Admin only)

| Method | Endpoint           | Access | Description              |
|--------|--------------------|--------|--------------------------|
| GET    | `/users/`          | Admin  | List all users           |
| GET    | `/users/<id>`      | Admin  | Get a specific user      |
| PATCH  | `/users/<id>`      | Admin  | Update name, role, status|
| DELETE | `/users/<id>`      | Admin  | Delete a user            |

#### Update User Example
```json
PATCH /users/2
{
    "role": "analyst",
    "is_active": false
}
```

---

### Financial Records

| Method | Endpoint                   | Access      | Description              |
|--------|----------------------------|-------------|--------------------------|
| GET    | `/financial/records`       | All roles   | List records with filters|
| GET    | `/financial/records/<id>`  | All roles   | Get a specific record    |
| POST   | `/financial/records`       | Admin       | Create a new record      |
| PUT    | `/financial/records/<id>`  | Admin       | Update a record          |
| DELETE | `/financial/records/<id>`  | Admin       | Delete a record          |

#### Create Record Example
```json
POST /financial/records
{
    "amount": 5000,
    "type": "income",
    "category": "salary",
    "date": "2026-04-01",
    "notes": "Monthly salary"
}
```

#### Filter Records Example
```
GET /financial/records?type=expense&category=rent&from_date=2026-01-01&to_date=2026-04-30
```

Supported filters: `type`, `category`, `from_date`, `to_date`

---

### Dashboard Analytics (Admin and Analyst)

| Method | Endpoint                          | Access           | Description                        |
|--------|-----------------------------------|------------------|------------------------------------|
| GET    | `/financial/dashboard/summary`    | Admin, Analyst   | Total income, expense, net balance, category breakdown, recent activity |
| GET    | `/financial/dashboard/trends`     | Admin, Analyst   | Monthly income and expense trends  |

#### Summary Response Example
```json
{
    "total_income": 5000.0,
    "total_expense": 1800.0,
    "net_balance": 3200.0,
    "category_totals": [
        { "category": "salary", "type": "income", "total": 5000.0 },
        { "category": "rent", "type": "expense", "total": 1500.0 },
        { "category": "food", "type": "expense", "total": 300.0 }
    ],
    "recent_activity": [ ... ]
}
```

---

## Authentication

All protected endpoints require a JWT token in the request header:

```
Authorization: Bearer <your_token>
```

The token is returned from the `/auth/login` endpoint.

---

## Error Handling

The API returns consistent error responses with appropriate HTTP status codes:

| Status Code | Meaning                              |
|-------------|--------------------------------------|
| 200         | Success                              |
| 201         | Created successfully                 |
| 400         | Bad request / validation error       |
| 401         | Unauthorized / invalid credentials   |
| 403         | Forbidden / insufficient role        |
| 404         | Resource not found                   |
| 409         | Conflict (e.g. email already exists) |

---

## Assumptions

- Three roles are supported: `viewer`, `analyst`, and `admin`
- Only `admin` can create, update, or delete financial records
- `analyst` can view records and access dashboard analytics
- `viewer` can only view financial records
- Financial record types are restricted to `income` or `expense`
- Date format for all records follows `YYYY-MM-DD`
- Passwords are hashed using Werkzeug's `generate_password_hash` before storing
- JWT tokens expire after 15 minutes by default
- An admin cannot delete their own account
- Users can be deactivated (soft disable) without deleting them

---

## Dependencies

```
flask
flask-sqlalchemy
flask-migrate
flask-jwt-extended
psycopg2-binary
python-dotenv
werkzeug
```

Install all with:

```bash
pip install -r requirements.txt
```

## Optional Enhancements Implemented

The following optional features have been implemented in addition to the core requirements:

### 1. Pagination
Financial records support pagination to handle large datasets efficiently.
- Default: 10 records per page
- Controlled via query params: `?page=1&per_page=10`
- Response includes: `total`, `page`, `per_page`, `total_pages`

### 2. Soft Delete
Financial records are never permanently deleted from the database.
- Deleted records are marked as `is_deleted=True`
- They are hidden from all API responses
- Data integrity is preserved for financial audit purposes

### 3. API Documentation
A dedicated `API_DOCS.md` file is included with:
- All endpoints documented
- Request body examples
- Filter options
- Error response codes