# Setup & Installation Guide

This document covers local development setup, environment variables, database configuration, and troubleshooting.

## System Prerequisites
- Python 3.10+
- MySQL 8.0+ (Optional if using SQLite)
- Modern Web Browser (Chrome, Firefox, Edge, Safari)

## Step-by-Step Backend Setup

1. **Clone repository & enter backend directory**:
   ```bash
   cd backend
   ```

2. **Configure Environment Variables**:
   Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```

3. **Database Initialization**:
   Apply migrations:
   ```bash
   py manage.py migrate
   ```

4. **Seed Realistic Data**:
   ```bash
   py manage.py seed_data
   ```

5. **Start Dev Server**:
   ```bash
   py manage.py runserver 0.0.0.0:8000
   ```

## Frontend Setup
No build or node_modules needed! Open `frontend/index.html` directly in your browser or serve via Live Server on port 5500.

## Troubleshooting Common Errors

### 1. `CORS Policy Error`
If running frontend on custom port (e.g., 5500), ensure `http://127.0.0.1:5500` is listed in `CORS_ALLOWED_ORIGINS` in `backend/config/settings.py`.

### 2. `MySQL Server has gone away`
Ensure `wait_timeout` and `max_allowed_packet` are configured appropriately in `my.cnf` / `my.ini`.
