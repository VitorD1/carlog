# CarLog

CarLog is a car service web app: clients book visits for their cars, mechanics write service protocols
and recommendations for future repairs, and clients can download every protocol as PDF.

## Setup

1. Create and activate a virtual environment:

        python -m venv .venv
        .venv\Scripts\activate

2. Install the dependencies:

        pip install -r requirements.txt

3. Copy `.env.example` to `.env` and set `SECRET_KEY`.
   Leave `DB_NAME` empty to use SQLite locally.

4. Apply the migrations and start the server:

        python manage.py migrate
        python manage.py runserver
