# Project summary

Living status for BE106 Flask API. Update as features land; setup/run stays in [`README.md`](README.md). Postman under [`postman/`](postman/); REST Client fixtures in [`api_testing.http`](api_testing.http).

**Last updated:** 2026-12-15

## API snapshot

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/` | Liveness JSON `{ "status": "ok" }` |
| GET | `/health` | Health JSON |
| GET | `/protected-test` | Auth check |
| GET | `/admin/ping` | Admin ping; missing user → `NOT_FOUND`; non-admin → `FORBIDDEN` |
| GET | `/users/me` | Current user |
| PATCH | `/users/me` | Update own username |
| POST | `/users/register` | Create user (username 3–80 chars; matches DB `String(80)`) |
| POST | `/users/login` | Login → `{ "access_token": "..." }` |
| GET | `/bills` | List current user’s bills |
| POST | `/bills` | Create a bill |
| GET | `/bills/<id>` | Get one bill; owner only |
| PATCH | `/bills/<id>` | Partial update; owner only |
| DELETE | `/bills/<id>` | Delete; owner only |

## Layout

- [`app/auth.py`](app/auth.py) — blueprint `auth` with `url_prefix='/users'` so `/users/...` URLs stay the same (`/register`, `/login`, `/me`). Holds `require_auth` and the user auth routes. Username on register/`PATCH /users/me` is 3–80 chars (`USERNAME_MAX_LEN = 80`), matching `User.username` `String(80)`.
- [`app/main.py`](app/main.py) — blueprint `main` for health, admin, and bills. Imports `require_auth` from `auth` to protect bill (and other) routes.
- [`app/__init__.py`](app/__init__.py) — `create_app()` registers both: `auth_blueprint` then `main_blueprint`.

Resources: `User` (auth) and `Bill` (owned via `user_id`). Protected routes use `@require_auth` from `auth` (Bearer JWT → `g.user_id`).

## Ownership (bills)

Bill reads/writes are scoped to the current user. Missing ids and other users’ bills both return the same non-enumerating `NOT_FOUND` (`"Bill not found."`) so ownership cannot be probed.

## Next step

Add Postman ATTACK requests for cross-user PATCH/DELETE (mirror `ATTACK get other users bill 404`).

## Open gaps

- `display_name` is validated on register and then dropped (not stored).
- Login JWT `role` claim is hard-coded `"user"`; DB `role` is what `/admin/ping` actually uses.
- DB columns for title/category remain wider than request validation (e.g. category DB 80 vs request 20). Username request max is 80 and matches the DB column.
