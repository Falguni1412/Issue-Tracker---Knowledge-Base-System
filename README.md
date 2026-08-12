# Nexus — Production-Grade SaaS Issue Tracker & Knowledge Base System

Nexus is a unified SaaS platform built for software engineering, IT support, and DevOps teams to track issues, collaborate on tickets, search technical documentation, and convert solved issues into reusable knowledge articles.

---

## Key Features

1. **Command-Center Style Dashboard**: Real-time KPIs (Total open issues, critical issues, assigned to me, overdue issues, average resolution time), ApexCharts resolution velocity, recently resolved stream, and live activity audit logs.
2. **Productivity-First 3-Pane Issue Workspace**: Split-pane layout (Filters | Ticket List | Selected Ticket Details & Timeline) with inline quick status, priority, and assignee updates without page reloads.
3. **Search-Before-You-Solve Issue Creation**: Live debounced Knowledge Base suggestions as users type issue descriptions to reduce duplicate support tickets.
4. **Developer Documentation Knowledge Base**: Code snippet copy buttons, Table of Contents (TOC), reading time estimates, helpful/not-helpful feedback voting, category navigation, and popular articles.
5. **Resolved Issue → KB Conversion Workflow**: One-click generation of structured Knowledge Base articles from resolved tickets.
6. **Command Palette (Ctrl + K)**: Keyboard-driven search & action overlay for power users.
7. **Global Universal Search**: Fast search across Issues, KB Articles, Users, Categories, and Tags.
8. **Role-Based Access Control (RBAC)**: Admin, Developer, Support Engineer, and Viewer roles with DRF custom permission classes.
9. **Dual Database Architecture**: Fully configured for **MySQL** (strict mode, custom index optimizations) with seamless dev fallback to SQLite.

---

## Tech Stack

- **Backend**: Python 3.12, Django 5.2, Django REST Framework (DRF), SimpleJWT (JWT Auth), MySQL Client
- **Frontend**: Vanilla HTML5, Modern CSS Design System (Custom properties, Light & Dark theme toggle), Vanilla JS SPA Router, ApexCharts
- **API Specification**: OpenAPI 3.0 via `drf-spectacular` (Swagger UI at `/api/docs/`)

---

## Quick Start

### 1. Backend Setup

```bash
cd backend

# Create & activate virtual environment (optional)
py -m venv venv
venv\Scripts\activate

# Install dependencies
py -m pip install -r requirements.txt

# Run migrations
py manage.py migrate

# Seed database with realistic SaaS demo data
py manage.py seed_data

# Start Django API server
py manage.py runserver
```

The API will be live at `http://127.0.0.1:8000/api/`.

### 2. Demo User Credentials

| Role | Email | Password |
|---|---|---|
| Admin | `admin@nexus.io` | `Password123!` |
| Developer | `dev1@nexus.io` | `Password123!` |
| Support Engineer | `support1@nexus.io` | `Password123!` |
| Viewer | `viewer@nexus.io` | `Password123!` |

### 3. Open Frontend SPA

Simply open `frontend/index.html` in any web browser!

---

## API Documentation & Postman

- **Swagger UI**: `http://127.0.0.1:8000/api/docs/`
- **ReDoc**: `http://127.0.0.1:8000/api/redoc/`
- **Postman Collection**: Exported at `postman/Issue_Tracker_KB.postman_collection.json`

---

## MySQL Configuration

To use MySQL instead of default SQLite, edit `backend/.env` or `backend/config/settings.py`:

```ini
DB_USE_SQLITE=False
DB_ENGINE=django.db.backends.mysql
DB_NAME=issue_tracker_kb
DB_USER=root
DB_PASSWORD=your_password
DB_HOST=127.0.0.1
DB_PORT=3306
```

Then create the MySQL database:
```sql
CREATE DATABASE issue_tracker_kb CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

---

## License

MIT License
