# Finance Data Processing and Access Control Dashboard

A production-ready Django REST Framework backend demonstrating **role-based access control (RBAC)**, **financial data modeling**, **ORM aggregations**, **JWT authentication**, and **Swagger documentation**.

---

## Table of Contents

- [Project Overview](#project-overview)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Setup Instructions](#setup-instructions)
- [API Endpoints](#api-endpoints)
- [Role-Based Access Control](#role-based-access-control)
- [Sample API Requests](#sample-api-requests)
- [Assumptions](#assumptions)

---

## Project Overview

This backend powers a **Finance Dashboard** that:

- Manages users with three distinct permission levels (viewer, analyst, admin)
- Tracks financial transactions (income and expenses) with category tagging
- Exposes aggregated dashboard data: total income, total expenses, net balance, and category breakdowns
- Protects all endpoints with JWT authentication and custom DRF permission classes
- Supports filtering, search, sorting, and pagination on transaction queries
- Implements soft deletion so transaction history is never permanently lost

---

## Tech Stack

| Layer           | Technology                         |
|-----------------|------------------------------------|
| Language        | Python 3.10+                       |
| Framework       | Django 4.2                         |
| API             | Django REST Framework 3.14         |
| Authentication  | djangorestframework-simplejwt 5.3  |
| API Docs        | drf-spectacular (Swagger/OpenAPI)  |
| Filtering       | django-filter 23+                  |
| Database        | SQLite (default, swappable)        |

---

## Project Structure

```
finance_dashboard/
├── finance_dashboard/          # Project config
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── core/                       # Shared utilities
│   ├── permissions.py          # Custom RBAC permission classes
│   └── pagination.py           # StandardResultsSetPagination
├── users/                      # User & role management
│   ├── models.py               # Custom User (AbstractUser + role)
│   ├── serializers.py          # Register, read, update serializers
│   ├── views.py                # Register, list, detail views
│   ├── admin.py
│   └── urls.py
├── finance/                    # Financial records & analytics
│   ├── models.py               # Transaction model + soft delete
│   ├── serializers.py          # TransactionSerializer w/ validation
│   ├── filters.py              # django-filter FilterSet
│   ├── views.py                # TransactionViewSet + DashboardSummaryView
│   ├── admin.py
│   └── urls.py
├── db.sqlite3                  # Auto-created on migrate
├── manage.py
└── requirements.txt
```

---

## Setup Instructions

### 1. Clone / navigate to the project directory

```powershell
cd c:\Users\Sahil\Desktop\Zorvyn\finance_dashboard
```

### 2. Install dependencies

```powershell
pip install -r requirements.txt
```

### 3. Run migrations

```powershell
python manage.py migrate
```

### 4. Create a superuser (admin role)

```powershell
python manage.py createsuperuser
```

> After creation, open the Django admin (`/admin/`) and set the superuser's `role` to **admin**.

### 5. Start the development server

```powershell
python manage.py runserver
```

### 6. Browse the API docs

Open your browser at **http://127.0.0.1:8000/api/docs/**

---

## API Endpoints

### Authentication

| Method | Endpoint              | Description            | Auth Required |
|--------|-----------------------|------------------------|---------------|
| POST   | `/api/token/`         | Obtain JWT token pair  | No            |
| POST   | `/api/token/refresh/` | Refresh access token   | No            |

### Users

| Method | Endpoint             | Description                      | Role Required |
|--------|----------------------|----------------------------------|---------------|
| POST   | `/api/users/register/` | Register a new user (viewer)   | Public        |
| GET    | `/api/users/`          | List all users                 | Admin         |
| GET    | `/api/users/<id>/`     | Get a specific user            | Admin         |
| PATCH  | `/api/users/<id>/`     | Update user role / is_active   | Admin         |

### Finance — Transactions

| Method | Endpoint                          | Description                          | Role Required    |
|--------|-----------------------------------|--------------------------------------|------------------|
| GET    | `/api/finance/transactions/`      | List transactions (paginated)        | Analyst / Admin  |
| POST   | `/api/finance/transactions/`      | Create a transaction                 | Admin            |
| GET    | `/api/finance/transactions/<id>/` | Retrieve a transaction               | Analyst / Admin  |
| PUT    | `/api/finance/transactions/<id>/` | Update a transaction                 | Admin            |
| PATCH  | `/api/finance/transactions/<id>/` | Partially update a transaction       | Admin            |
| DELETE | `/api/finance/transactions/<id>/` | Soft-delete a transaction            | Admin            |

**Query params for listing:**

| Param       | Description                         | Example                  |
|-------------|-------------------------------------|--------------------------|
| `type`      | Filter by income/expense            | `?type=income`           |
| `category`  | Filter by category                  | `?category=salary`       |
| `date_from` | Filter from date (inclusive)        | `?date_from=2025-01-01`  |
| `date_to`   | Filter to date (inclusive)          | `?date_to=2025-12-31`    |
| `search`    | Search description or category      | `?search=rent`           |
| `ordering`  | Sort by field                       | `?ordering=-amount`      |
| `page`      | Pagination page number              | `?page=2`                |
| `page_size` | Items per page (max 100)            | `?page_size=20`          |

### Finance — Dashboard

| Method | Endpoint                  | Description              | Role Required   |
|--------|---------------------------|--------------------------|-----------------|
| GET    | `/api/finance/dashboard/` | Aggregated summary data  | Analyst / Admin |

---

## Role-Based Access Control

| Feature                         | Viewer | Analyst | Admin |
|---------------------------------|--------|---------|-------|
| Register / Login                | ✅     | ✅      | ✅    |
| List / retrieve transactions    | ❌     | ✅      | ✅    |
| Create transaction              | ❌     | ❌      | ✅    |
| Update / delete transaction     | ❌     | ❌      | ✅    |
| View dashboard summary          | ❌     | ✅      | ✅    |
| List / manage users             | ❌     | ❌      | ✅    |

Unauthorized actions return **HTTP 403 Forbidden**.

---

## Sample API Requests

### Register a user

```http
POST /api/users/register/
Content-Type: application/json

{
  "username": "alice",
  "email": "alice@example.com",
  "password": "securepass123"
}
```

**Response 201:**
```json
{
  "detail": "User registered successfully.",
  "user": {
    "id": 2,
    "username": "alice",
    "email": "alice@example.com",
    "role": "viewer",
    "is_active": true,
    "date_joined": "2026-04-06T14:00:00Z"
  }
}
```

### Obtain JWT tokens

```http
POST /api/token/
Content-Type: application/json

{
  "username": "alice",
  "password": "securepass123"
}
```

**Response 200:**
```json
{
  "access": "<access_token>",
  "refresh": "<refresh_token>"
}
```

### Create a transaction (admin)

```http
POST /api/finance/transactions/
Authorization: Bearer <admin_access_token>
Content-Type: application/json

{
  "amount": "4500.00",
  "type": "income",
  "category": "salary",
  "date": "2026-04-01",
  "description": "Monthly salary for April"
}
```

**Response 201:**
```json
{
  "id": 1,
  "amount": "4500.00",
  "type": "income",
  "category": "salary",
  "date": "2026-04-01",
  "description": "Monthly salary for April",
  "created_by": 1,
  "created_by_username": "admin",
  "is_deleted": false,
  "created_at": "2026-04-06T14:05:00Z",
  "updated_at": "2026-04-06T14:05:00Z"
}
```

### Dashboard summary (analyst or admin)

```http
GET /api/finance/dashboard/
Authorization: Bearer <analyst_access_token>
```

**Response 200:**
```json
{
  "total_income": "8500.00",
  "total_expenses": "3200.00",
  "net_balance": "5300.00",
  "category_breakdown": [
    {"category": "rent", "type": "expense", "total": "1500.00"},
    {"category": "salary", "type": "income", "total": "8500.00"},
    {"category": "utilities", "type": "expense", "total": "1700.00"}
  ],
  "recent_transactions": [
    {
      "id": 3,
      "amount": "1700.00",
      "type": "expense",
      "category": "utilities",
      "date": "2026-04-05",
      "description": "Electricity and internet bill"
    }
  ]
}
```

---

## Assumptions

1. **Roles are assigned on registration**: all new users start as `viewer`. Only an admin can escalate roles via `PATCH /api/users/<id>/`.
2. **Superuser role**: Django's `createsuperuser` creates the first admin account; you must manually set `role=admin` via the Django admin panel (`/admin/`) or shell.
3. **Soft delete**: `DELETE` on a transaction sets `is_deleted=True`. The record is excluded from all normal queries but visible in the Django admin.
4. **Transaction categories**: predefined choices are used for data consistency. The `other` category catches anything outside the predefined list.
5. **SQLite in development**: the project uses SQLite by default. Swap in PostgreSQL by updating `DATABASES` in `settings.py`.
6. **No email verification**: registration is frictionless for demo purposes. Add `django-allauth` for production email flows.
7. **CORS**: not configured. Add `django-cors-headers` if a frontend is consuming this API from a different origin.
