# Project summary

Living status for BE106 Flask API. Update this as features land; keep [`README.md`](README.md) for setup/run.

**Last updated:** 2026-11-24

## What’s in place

- Flask app factory (`create_app`) + config classes (dev / test / prod)
- SQLAlchemy `User` model + Flask-Migrate (`users` table)
- `POST /users/register` — validates input, hashes password, stores `password_hash`
- `POST /users/login` — verifies credentials, returns HS256 JWT (`access_token`)
- Health/liveness routes; REST Client fixtures in [`api_testing.http`](api_testing.http)

## Core resource + models

**Main resource:** users (auth identity for the API).

| Model | Table | Notes |
|-------|--------|--------|
| `User` | `users` | `id`, `username` (unique), `password_hash`, `created_at` |

No other models yet; no relationships. `role` is not a DB field — login hard-codes `"user"` in the JWT.

## Auth flow (current)

1. Register → hashed password stored.
2. Login (`POST /users/login` in [`app/main.py`](app/main.py)) → lookup by username, `check_password_hash`, then issue JWT.
3. Token claims: `sub` (string user id), `role` (`"user"`), `exp` (UTC now + `JWT_ACCESS_TOKEN_EXPIRES`).
4. Config: `JWT_SECRET_KEY` (from env `JWT_SECRET`), `JWT_ACCESS_TOKEN_EXPIRES` (30 min) in [`app/config.py`](app/config.py).

Protected routes / auth decorator: **not built yet**.

## Structure

| Piece | Location |
|-------|----------|
| Application factory | `create_app()` in [`app/__init__.py`](app/__init__.py) |
| Blueprint | `main` defined in [`app/main.py`](app/main.py), registered in `create_app` |
| Models | [`app/models.py`](app/models.py) |
| Extensions | [`app/extensions.py`](app/extensions.py) (`db`, `migrate`) |
| Config | [`app/config.py`](app/config.py) |

## API snapshot

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/` | Liveness |
| GET | `/health` | Health JSON |
| POST | `/users/register` | Create user |
| POST | `/users/login` | Login → `{ "access_token": "..." }` |

## Next step

**Protecting routes with decorators:** add a decorator that reads `Authorization: Bearer <token>`, verifies the JWT with `JWT_SECRET_KEY` (HS256, check `exp`), attaches the user (or claims) to the request, and returns a generic 401 if the header/token is missing or invalid. Use it on routes that should require a logged-in user.
