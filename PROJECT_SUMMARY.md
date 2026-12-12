# Project summary

Living status for BE106 Flask API. Update this as features land; keep [`README.md`](README.md) for setup/run.

**Last updated:** 2026-12-11

## What’s in place

- Flask app factory (`create_app`) + config classes (dev / test / prod)
- SQLAlchemy `User` + `Bill` models + Flask-Migrate
- `POST /users/register` — validates input, hashes password, stores `password_hash`
- `POST /users/login` — verifies credentials, returns HS256 JWT (`access_token`)
- `require_auth` — reads `Authorization: Bearer <token>`, verifies the JWT, sets `g.user_id`
- `GET /protected-test` — sample route behind `require_auth`
- `GET /users/me` — current user profile (auth required)
- `PATCH /users/me` — update own username (auth required)
- `GET /bills`, `POST /bills` — list/create own bills (scoped to `g.user_id`)
- `GET /bills/<id>` — fetch one bill by id (auth + ownership via `g.user_id`; non-enumerating 404)
- `PATCH /bills/<id>` — partial update by id (auth required; **no ownership filter yet** — any logged-in user can mutate any bill)
- `DELETE /bills/<id>` — delete by id (auth required; **no ownership filter yet** — any logged-in user can delete any bill)
- Health/liveness routes; REST Client fixtures in [`api_testing.http`](api_testing.http); Postman under [`postman/`](postman/)

## Core resource + models

**Main resources:** users (auth identity) and bills (owned by a user).

| Model | Table | Notes |
|-------|--------|--------|
| `User` | `users` | `id`, `username` (unique), `password_hash`, `role` (default `"user"`), `created_at` |
| `Bill` | `bills` | `id`, `title`, `amount`, `due_date`, optional `description`/`category`, `is_paid`, `paid_at`, `user_id` → `users.id` |

Login still hard-codes `"role": "user"` in the JWT; `/admin/ping` checks `user.role` in the DB.

Register accepts an optional `display_name` (max 17 characters) and rejects it when too long, but it is not a column and is not stored.

## Auth flow (current)

1. Register → hashed password stored.
2. Login (`POST /users/login` in [`app/main.py`](app/main.py)) → lookup by username, `check_password_hash`, then issue JWT.
3. Token claims: `sub` (string user id), `role` (`"user"`), `exp` (UTC now + `JWT_ACCESS_TOKEN_EXPIRES`).
4. Config: `JWT_SECRET_KEY` (from env `JWT_SECRET`), `JWT_ACCESS_TOKEN_EXPIRES` (30 min) in [`app/config.py`](app/config.py).
5. Protected routes use `@require_auth` in [`app/main.py`](app/main.py). It expects `Authorization: Bearer <token>`, decodes with `JWT_SECRET_KEY` and `HS256` (PyJWT checks `exp`), and sets `g.user_id` from `sub`.
   - Missing header, non-Bearer scheme, or invalid token → `401` with `"Invalid or missing token."`
   - Expired token → `401` with `"Token has expired."`
6. Routes currently behind `@require_auth`: `GET /protected-test`, `GET /admin/ping`, `GET /users/me`, `PATCH /users/me`, `GET /bills`, `POST /bills`, `GET /bills/<id>`, `PATCH /bills/<id>`, `DELETE /bills/<id>`.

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
| GET | `/admin/ping` | Admin-only ping; requires Bearer token + `role=admin` |
| GET | `/users/me` | Current user; requires Bearer token |
| PATCH | `/users/me` | Update own username; requires Bearer token |
| POST | `/users/register` | Create user |
| POST | `/users/login` | Login → `{ "access_token": "..." }` |
| GET | `/bills` | List current user’s bills |
| POST | `/bills` | Create a bill for current user |
| GET | `/bills/<id>` | Get one bill by id; owner only (non-enumerating 404) |
| PATCH | `/bills/<id>` | Partial update by id; auth only — **ownership gap** |
| DELETE | `/bills/<id>` | Delete by id; auth only — **ownership gap** |

## Ownership (bills)

| Route | Lookup | Safe? |
|-------|--------|-------|
| `GET /bills` | `filter_by(user_id=g.user_id)` | Yes |
| `POST /bills` | Sets `user_id=g.user_id` on create | Yes |
| `GET /bills/<id>` | `filter_by(id=..., user_id=g.user_id)`; same `NOT_FOUND` 404 if missing or not yours | Yes |
| `PATCH /bills/<id>` | `Bill.query.get(bill_id)` only | **No** — any authenticated user can update any bill |
| `DELETE /bills/<id>` | `Bill.query.get(bill_id)` only | **No** — any authenticated user can delete any bill |

Code comments in `update_bill` / `delete_bill` note that the ownership filter comes later (intentionally deferred for the next lesson).

## Next step

Add the same ownership rule to `PATCH` and `DELETE` as `GET /bills/<id>`: look up with `id` + `g.user_id`, return the same `NOT_FOUND` 404 when missing or not yours. Then add Postman ATTACK requests for cross-user PATCH/DELETE (mirror `ATTACK get other users bill 404`).

## Open gaps

- **AuthZ:** `PATCH` / `DELETE /bills/<id>` lack owner checks (see Ownership table).
- `display_name` is validated on register and then dropped (not stored).
- Login JWT `role` claim is hard-coded `"user"`; DB `role` is what `/admin/ping` actually uses.
