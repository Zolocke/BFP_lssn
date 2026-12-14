# Backend Flask Project

A Flask API for BE106 with health checks, user registration, JWT login, protected `/users/me` routes, and owned bills CRUD.

Living API status and route list: [`PROJECT_SUMMARY.md`](PROJECT_SUMMARY.md).

## Setup

```bash
# create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

# install dependencies
pip install -r requirements.txt

# copy env file at the project root
cp .env.example .env
```

Edit `.env` with the values below (local defaults work as-is for development).

## Run

```bash
export FLASK_APP=app
flask db upgrade
flask run
```

`FLASK_APP=app` tells Flask to load the `app` package (it uses `create_app()` inside). Run migrations before the first start so the database schema exists.

## Environment variables

Set these in `.env` at the project root:

```
FLASK_CONFIG=development
JWT_SECRET=your-secret-key-here
DATABASE_URL=sqlite:///dev.db
```

For production, set a real `DATABASE_URL` (for example Postgres) instead of SQLite.

## Passwords / User

The `User` model (`app/models.py`) stores **`password_hash`**, never plaintext. `POST /users/register` hashes with Werkzeug’s `generate_password_hash` before insert. See [`PROJECT_SUMMARY.md`](PROJECT_SUMMARY.md) for known gaps (`display_name`, JWT vs DB role).

## Database migrations

Flask-Migrate creates and updates the schema. Apply pending migrations with:

```bash
flask db upgrade
```

After model changes:

```bash
flask db migrate -m "describe your change"
flask db upgrade
```

## Testing

With the server running, use [`api_testing.http`](api_testing.http) (VS Code / Cursor REST Client), Postman under [`postman/`](postman/), or curl against `http://127.0.0.1:5000`.

## See also

- [`PROJECT_SUMMARY.md`](PROJECT_SUMMARY.md) — living status, routes, ownership notes, next steps
- [`HTTP_STATUS_CODES.md`](HTTP_STATUS_CODES.md) — quick reference for API response codes
