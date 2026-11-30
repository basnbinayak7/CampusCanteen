# College Canteen Management System

A Django web application for a college canteen. It includes student/teacher registration, menu browsing, a cart, checkout, and order tracking, with management features available through Django Admin.

## Features
- Student and teacher registration/login
- Food menu with categories and availability
- Add items to cart and update quantities
- Checkout with takeaway or dine-in order type
- Order history/status
- Admin management of food items and orders

## Tech stack
- Python
- Django
- SQLite (development database)
- HTML/CSS templates

## Setup
Create and activate a virtual environment:

**Windows**
```bash
python -m venv .venv
.venv\Scripts\activate
```

**macOS/Linux**
```bash
python -m venv .venv
source .venv/bin/activate
```

Install packages:
```bash
pip install -r requirements.txt
```

Apply database migrations:
```bash
python manage.py migrate
```

Create an admin account:
```bash
python manage.py createsuperuser
```

Run locally:
```bash
python manage.py runserver
```

Open `http://127.0.0.1:8000/`.

## Admin
Visit `http://127.0.0.1:8000/admin/` and sign in using the superuser created above.

## Important
The included database has been excluded from this GitHub-ready package to avoid publishing local data. Run migrations to create a fresh database. The Django secret key is read from an environment variable, with a development-only fallback. Do not use the fallback in production.

## Repository structure
- `canteen/` — application models, views, forms, routes, and admin
- `config/` — Django project configuration
- `templates/` — HTML templates
- `static/` — CSS and image assets
- `manage.py` — Django command-line utility
