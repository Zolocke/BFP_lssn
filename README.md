# Backend Flask Project

A Flask API for BE106 with health checks, user registration, JWT login, and protected `/users/me` routes.

Project status / shareable notes: [`PROJECT_SUMMARY.md`](PROJECT_SUMMARY.md).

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

## User model

The SQLAlchemy model is **`User`**, defined in [`app/models.py`](app/models.py), mapped to the `users` table.

Password-related field: **`password_hash`** (not plaintext `password`). There has never been a separate `password` column.

`POST /users/register` hashes with Werkzeug’s `generate_password_hash` before insert, so rows created through that route store a hash (e.g. `scrypt:...`), not the raw password.

To verify a stored hash in a Flask shell (example password from [`api_testing.http`](api_testing.http)):

```python
from app import create_app
from app.models import User
from werkzeug.security import check_password_hash

app = create_app()
app.app_context().push()

user = User.query.filter_by(username="alice").first()
print("Correct:", check_password_hash(user.password_hash, "secret12"))
print("Wrong:", check_password_hash(user.password_hash, "not-that-password"))
```

If you ever find older rows that look like plaintext (or were created outside `/users/register`), delete them and re-register so every row uses a real `password_hash`.

## API

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/` | Liveness (`ok`) |
| GET | `/health` | Health JSON |
| GET | `/protected-test` | Auth check; requires Bearer token |
| GET | `/users/me` | Current user; requires Bearer token |
| PATCH | `/users/me` | Update own username; requires Bearer token |
| POST | `/users/register` | Create user (stores `password_hash`) |
| POST | `/users/login` | Verify credentials; return JWT |

Protected routes expect `Authorization: Bearer <access_token>` from login.

### `POST /users/register`

JSON body:

- `username` (required)
- `password` (required; hashed server-side into `password_hash`)
- `display_name` (optional)

Success (`201`):

```json
{ "id": 1, "username": "alice" }
```

Errors: `400` validation, `409` username taken.

### `POST /users/login`

JSON body:

- `username` (required)
- `password` (required)

Success (`200`):

```json
{ "access_token": "<jwt>" }
```

JWT claims: `sub` (string user id), `role` (`"user"`), `exp`. Signed HS256 with `JWT_SECRET_KEY`; lifetime from `JWT_ACCESS_TOKEN_EXPIRES`.

Errors: `400` validation, `401` invalid username or password (same generic shape for both).

## Testing

With the server running, use [`api_testing.http`](api_testing.http) (VS Code / Cursor REST Client) or curl against `http://127.0.0.1:5000`.

## Database migrations

Flask-Migrate is set up. The initial migration creates the `users` table (`id`, `username`, `password_hash`, `created_at`).

```bash
# apply migrations
flask db upgrade
```

After model changes:

```bash
flask db migrate -m "describe your change"
flask db upgrade
```

## See also

- [`PROJECT_SUMMARY.md`](PROJECT_SUMMARY.md) — living status, auth, structure, next steps
- [`HTTP_STATUS_CODES.md`](HTTP_STATUS_CODES.md) — quick reference for API response codes
