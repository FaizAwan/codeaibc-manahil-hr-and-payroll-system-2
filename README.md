# HR & Payroll System (Django + PostgreSQL SaaS)

A multi-tenant HR and payroll web app. Every business signs up, pays PKR 6,000/month,
and manages its own employees, departments, attendance, leave requests and salary slips.

## Project layout

- `index.html`, `about.html`, `features.html`, `services.html`, `contact.html`, `login.html`, `signup.html`, `css/stylex.css`, `js/` — public front website (static)
- `server/` — Django project
  - `hrpayroll/` settings and URLs
  - `accounts/` users, tenants, plans, subscriptions, payments, tenant & subscription middleware
  - `core/` employees, departments, attendance, leaves, salaries, dashboard, reports (all with `tenant`)
  - `website/` public contact form saved to PostgreSQL
  - `superadmin/` super admin panel API
  - `templates/` app pages, `static/` app JS and CSS
- `database/schema.sql` — PostgreSQL reference schema

## How to run (beginner steps)

1. Install **Python 3.11+** and **PostgreSQL 14+**.
2. Create a database: open `psql` and run `CREATE DATABASE hrpayroll;`
3. Go into the server folder and create a virtual environment:
   ```
   cd server
   python -m venv .venv
   .venv\Scripts\activate        (Windows)   or   source .venv/bin/activate (Mac/Linux)
   pip install -r requirements.txt
   ```
4. Copy `server/.env.example` to `server/.env` and set your PostgreSQL password and a secret key.
5. Create the tables:
   ```
   python manage.py makemigrations accounts core website superadmin
   python manage.py migrate
   ```
6. Create the super admin (owner of the SaaS):
   ```
   python manage.py createsuperuser
   ```
   Then log in at `/login.html`; super admins are redirected to `/super/`.
7. Start the server: `python manage.py runserver` and open `http://127.0.0.1:8000/index.html`.

## Roles

- **HR officer**: full control of employees, departments, attendance, salaries, reports and billing.
- **Manager**: sees employees of departments they manage, records attendance, approves leaves.
- **Employee**: sees only their own record, leaves and salary slips.

## Security

- Passwords are hashed by Django (PBKDF2) and validated for strength.
- Every query filters by `tenant` (taken from the logged-in user, never from the request body).
- CSRF protection is on for all POST/PUT/DELETE calls (the JS sends the token).
- Tenants with unpaid or expired subscriptions get HTTP 402 from the API and are sent to billing.
- Credentials live only in `server/.env`, never in code.