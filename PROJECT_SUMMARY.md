# Project summary

Living status for BE106 Flask API. Update this as features land; keep [`README.md`](README.md) for setup/run.

**Last updated:** 2026-12-02

## What’s in place

- Flask app factory (`create_app`) + config classes (dev / test / prod)
- SQLAlchemy `User` model + Flask-Migrate (`users` table)
- `POST /users/register` — validates input, hashes password, stores `password_hash`
- `POST /users/login` — verifies credentials, returns HS256 JWT (`access_token`)
- `require_auth` — reads `Authorization: Bearer <token>`, verifies the JWT, sets `g.user_id`
- `GET /protected-test` — sample route behind `require_auth`
- `GET /users/me` — current user profile (auth required)
- `PATCH /users/me` — update own username (auth required)
- Health/liveness routes; REST Client fixtures in [`api_testing.http`](api_testing.http)

## Core resource + models

**Main resource:** users (auth identity for the API).

| Model | Table | Notes |
|-------|--------|--------|
| `User` | `users` | `id`, `username` (unique), `password_hash`, `created_at` |

No other models yet; no relationships. `role` is not a DB field — login hard-codes `"user"` in the JWT.

Register accepts an optional `display_name` (max 17 characters) and rejects it when too long, but it is not a column and is not stored.

## Auth flow (current)

1. Register → hashed password stored.
2. Login (`POST /users/login` in [`app/main.py`](app/main.py)) → lookup by username, `check_password_hash`, then issue JWT.
3. Token claims: `sub` (string user id), `role` (`"user"`), `exp` (UTC now + `JWT_ACCESS_TOKEN_EXPIRES`).
4. Config: `JWT_SECRET_KEY` (from env `JWT_SECRET`), `JWT_ACCESS_TOKEN_EXPIRES` (30 min) in [`app/config.py`](app/config.py).
5. Protected routes use `@require_auth` in [`app/main.py`](app/main.py). It expects `Authorization: Bearer <token>`, decodes with `JWT_SECRET_KEY` and `HS256` (PyJWT checks `exp`), and sets `g.user_id` from `sub`.
   - Missing header, non-Bearer scheme, or invalid token → `401` with `"Invalid or missing token."`
   - Expired token → `401` with `"Token has expired."`
6. Routes currently behind `@require_auth`: `GET /protected-test`, `GET /users/me`, `PATCH /users/me`.

## Structure

| Piece | Location |
|-------|----------|
| Application factory | `create_app()` in [`app/__init__.py`](app/__init__.py) |
| Blueprint | `main` defined in [`app/main.py`](app/main.py), registered in `create_app` |
| Auth decorator | `require_auth` in [`app/main.py`](app/main.py) |
| Models | [`app/models.py`](app/models.py) |
| Extensions | [`app/extensions.py`](app/extensions.py) (`db`, `migrate`) |
| Config | [`app/config.py`](app/config.py) |

## API snapshot

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/` | Liveness |
| GET | `/health` | Health JSON |
| GET | `/protected-test` | Auth check; requires Bearer token |
| GET | `/users/me` | Current user; requires Bearer token |
| PATCH | `/users/me` | Update own username; requires Bearer token |
| POST | `/users/register` | Create user |
| POST | `/users/login` | Login → `{ "access_token": "..." }` |

## Next step

Add a second resource (for example posts or notes) owned by `User`, with a foreign key relationship and CRUD routes protected by `@require_auth`. That forces practice with model relationships, ownership checks via `g.user_id`, and a migration — the natural next lesson after auth + `/users/me`.

Open gaps already in the code (optional cleanup later): `display_name` is validated and then dropped, and `role` is still a hard-coded JWT claim rather than a stored field.
