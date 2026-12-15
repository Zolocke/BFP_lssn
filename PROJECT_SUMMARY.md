# Project summary

Living status for BE106 Flask API. Update as features land; setup/run stays in [`README.md`](README.md). Postman under [`postman/`](postman/); REST Client fixtures in [`api_testing.http`](api_testing.http).

**Last updated:** 2026-12-14

## API snapshot

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/` | Liveness JSON `{ "status": "ok" }` |
| GET | `/health` | Health JSON |
| GET | `/protected-test` | Auth check |
| GET | `/admin/ping` | Admin ping; missing user → `NOT_FOUND`; non-admin → `FORBIDDEN` |
| GET | `/users/me` | Current user |
| PATCH | `/users/me` | Update own username |
| POST | `/users/register` | Create user |
| POST | `/users/login` | Login → `{ "access_token": "..." }` |
| GET | `/bills` | List current user’s bills |
| POST | `/bills` | Create a bill |
| GET | `/bills/<id>` | Get one bill; owner only |
| PATCH | `/bills/<id>` | Partial update; owner only |
| DELETE | `/bills/<id>` | Delete; owner only |

Resources: `User` (auth) and `Bill` (owned via `user_id`). Protected routes use `@require_auth` (Bearer JWT → `g.user_id`).

## Ownership (bills)

Bill reads/writes are scoped to the current user. Missing ids and other users’ bills both return the same non-enumerating `NOT_FOUND` (`"Bill not found."`) so ownership cannot be probed.

## Next step

Add Postman ATTACK requests for cross-user PATCH/DELETE (mirror `ATTACK get other users bill 404`).

## Open gaps

- `display_name` is validated on register and then dropped (not stored).
- Login JWT `role` claim is hard-coded `"user"`; DB `role` is what `/admin/ping` actually uses.
- DB columns for title/category/username remain wider than request validation (e.g. category DB 80 vs request 20).
