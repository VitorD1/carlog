# CarLog

CarLog is a car service web app. Clients keep their cars in one place and book visits.
Mechanics accept the visits, write service protocols with labor and parts, and leave
recommendations for future repairs. Every protocol can be downloaded as PDF.

**Live demo:** https://vitord1.eu.pythonanywhere.com

**Demo accounts** (test data only):

| Role | Username | Password |
|---|---|---|
| Client | `test_client` | `11111test` |
| Mechanic | `test_mechanic` | `22222test` |

The client has a car and a pending appointment. Log in as the mechanic to accept it and write a protocol.

The user interface is in Bulgarian.

## Features

- **Users and roles**
  - Custom user model (`AppUser`) with a unique email and a `Profile` created by a signal.
  - Clients (every registered user), plus `Mechanics` and `Managers` groups with their own permissions.
  - The groups are created automatically after `migrate`.
- **Cars** - clients add, edit and delete their own cars. Plate, year and VIN are validated.
- **Appointments** - clients book a visit for a future date, mechanics accept or reject it.
- **Service catalog** - categories and operations with labor prices, seeded by a data migration.
- **Protocols** - mechanics pick operations from the catalog and add parts.
  Labor, parts and grand totals are calculated automatically.
  A new protocol raises the car mileage and closes the matching recommendations.
- **PDF export** - the "Принтиране" button renders the protocol as PDF with a Cyrillic font.
- **Recommendations** - future repairs by date and/or mileage, with an overdue status.
- **REST API** - built with Django REST Framework (see below).
- **Background tasks** - Celery tasks email the client about every new protocol and
  remind clients about overdue recommendations.
- **Custom middleware** - `LastSeenMiddleware` stores the last activity time of every logged user.
- Search, sorting and pagination, custom template tags and filters, custom 404, 403 and 500 pages.

## Tech stack

- Python 3.13, Django 6.1, Django REST Framework
- Celery 5 (Redis as broker, optional)
- xhtml2pdf for PDF generation
- SQLite by default, PostgreSQL or MySQL through environment variables
- Bootstrap 5

## Project structure

| App | Purpose |
|---|---|
| `accounts` | user model, profile, registration, login |
| `catalog` | service categories, operations, mechanics list |
| `cars` | clients' cars |
| `appointments` | visit requests |
| `protocols` | protocols, parts, recommendations, PDF, Celery tasks |
| `api` | REST API serializers, views and permissions |
| `common` | home page, mixins, middleware, template tags, groups setup |

## Local setup

1. Clone the repository and open the folder:

        git clone https://github.com/VitorD1/carlog
        cd carlog

2. Create and activate a virtual environment:

        python -m venv .venv
        .venv\Scripts\activate

   On Linux or macOS use `source .venv/bin/activate`.

3. Install the dependencies:

        pip install -r requirements.txt

4. Copy `.env.example` to `.env` and set your own `SECRET_KEY` (see the table below).

5. Apply the migrations, create an admin and start the server:

        python manage.py migrate
        python manage.py createsuperuser
        python manage.py runserver

6. Open http://127.0.0.1:8000. To make a user a mechanic, add them to the `Mechanics` group in the admin.

## Environment variables

| Variable | Example | Description |
|---|---|---|
| `SECRET_KEY` | `a-long-random-string` | Django secret key. Required. |
| `DEBUG` | `True` | `True` for local work, `False` in production. |
| `ALLOWED_HOSTS` | `127.0.0.1,localhost` | Comma-separated host names. |
| `CSRF_TRUSTED_ORIGINS` | `https://example.com` | Comma-separated origins, needed in production. |
| `DB_ENGINE` | `sqlite3` | `sqlite3`, `postgresql` or `mysql`. |
| `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` | | Used only when `DB_ENGINE` is not `sqlite3`. |
| `CELERY_BROKER_URL` | `redis://127.0.0.1:6379` | Optional. When empty, Celery tasks run right away in the same process. |

A sample file is included: `.env.example`. The real `.env` is never committed.

## Running the tests

    python manage.py test

26 tests cover the profile signal, registration, car ownership, validation, photo cleaning,
appointment statuses, protocol totals, PDF access, reminders and the API.

## REST API

The API uses session authentication, so log in through the site first.

| Method | URL | Access | Description |
|---|---|---|---|
| GET | `/api/operations/` | everyone | service catalog with prices |
| GET, POST | `/api/cars/` | logged users | own cars, create a car |
| GET, PUT, PATCH, DELETE | `/api/cars/<id>/` | car owner | car details |
| GET | `/api/protocols/` | logged users | clients: protocols for their cars, mechanics: their protocols |
| GET | `/api/protocols/<id>/` | car owner or mechanic | protocol with operations, parts and totals |

Example response for `/api/protocols/1/`:

```json
{
    "id": 1,
    "car": "Opel Astra (CA1234AB)",
    "mechanic": "mechanic1",
    "date": "2026-12-07",
    "mileage": 150000,
    "operations": [{"code": "3.1", "name": "Смяна на двигателно масло и маслен филтър", "labor_price": "30.00"}],
    "parts": [{"name": "маслен филтър", "quantity": 1, "unit_price": "10.00", "total": "10.00"}],
    "labor_total": "30.00",
    "parts_total": "10.00",
    "total": "40.00",
    "notes": ""
}
```

## Background tasks (Celery)

- `protocols.tasks.send_protocol_email` runs after a new protocol is saved.
- `protocols.tasks.remind_recommendations` sends one reminder for every overdue recommendation.
  It is scheduled once a day with Celery Beat and can also be run as a command:

        python manage.py remind_recommendations

To run a real worker, set `CELERY_BROKER_URL` to a Redis server (local or Redis Cloud) and start:

    celery -A carlog worker -P solo --loglevel=info
    celery -A carlog beat --loglevel=info

Without a broker the tasks run immediately inside the request, so the app also works without Redis.
Emails are printed to the console (the console `EmailBackend` is used).

## Deployment (PythonAnywhere)

The live demo runs on a free PythonAnywhere account with SQLite.

1. Open a Bash console, clone the repository and install the dependencies:

        git clone https://github.com/VitorD1/carlog
        mkvirtualenv carlog --python=python3.13
        cd carlog
        pip install -r requirements.txt

2. Create `.env` on the server with `DEBUG=False`, a new `SECRET_KEY`,
   `ALLOWED_HOSTS=<username>.eu.pythonanywhere.com` and
   `CSRF_TRUSTED_ORIGINS=https://<username>.eu.pythonanywhere.com`.

3. Prepare the database and the static files:

        python manage.py migrate
        python manage.py collectstatic --noinput
        python manage.py createsuperuser

4. In the **Web** tab create a web app with **Manual configuration** (Python 3.13) and set:
   - Source code and working directory: `/home/<username>/carlog`
   - Virtualenv: `/home/<username>/.virtualenvs/carlog`
   - Static files: `/static/` to `/home/<username>/carlog/staticfiles`, `/media/` to `/home/<username>/carlog/media`

5. Replace the content of the WSGI file with:

        import os
        import sys

        path = '/home/<username>/carlog'
        if path not in sys.path:
            sys.path.append(path)

        os.environ['DJANGO_SETTINGS_MODULE'] = 'carlog.settings'

        from django.core.wsgi import get_wsgi_application
        application = get_wsgi_application()

6. Press **Reload**.

To update the site later run `git pull`, `pip install -r requirements.txt`, `migrate` and `collectstatic`, then press **Reload**.

## Security

- Secrets live only in `.env`, which is ignored by Git.
- `DEBUG=False` in production and HTTPS on the live site.
- Passwords are hashed by Django, all forms use CSRF tokens and templates escape user input.
- Users see only their own cars, appointments and protocols. Other users get 404 or 403.
- Mechanic pages and actions are protected by group membership.
- Uploaded photos are resized and saved again without EXIF metadata, so GPS location and camera data are never stored.

## Credits

- PDF font: DejaVu Sans, free license (see `static/fonts/DejaVu-LICENSE.txt`).
