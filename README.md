# Backend Flask Project

A Flask API for BE106 with health checks, user registration, JWT login, protected routes, and owned bills CRUD.

## Run with Docker Compose

**Prerequisite:** [Docker Desktop](https://www.docker.com/products/docker-desktop/) installed and running.

From the project root:

```bash
cp .env.example .env
docker compose up --build
```

That starts Postgres and the API. Migrations run automatically on startup.

Verify:

```bash
curl http://127.0.0.1:5000/health
```

Expected: `{"status":"ok"}` with HTTP 200.

Stop the stack with `docker compose down`.

## Environment variables

Copy [`.env.example`](.env.example) to `.env` at the project root. Replace the placeholders:

```
FLASK_CONFIG=development
JWT_SECRET=change-me
POSTGRES_USER=bills
POSTGRES_PASSWORD=change-me
POSTGRES_DB=bills
DATABASE_URL=postgresql+psycopg2://bills:change-me@db:5432/bills
```

Use your own `JWT_SECRET` and `POSTGRES_PASSWORD`. Keep the database hostname as `db` so the API can reach Postgres on the Compose network. Do not commit `.env`.

## API

The API includes register, login, JWT-protected routes, and CRUD on bills. A logged-in user can create and read their own bills. Another user’s bill is refused.

Route list: [`PROJECT_SUMMARY.md`](PROJECT_SUMMARY.md). Manual checks: [`api_testing.http`](api_testing.http) or [`postman/`](postman/).

## See also

- [`PROJECT_SUMMARY.md`](PROJECT_SUMMARY.md) — living status, routes, ownership notes
- [`HTTP_STATUS_CODES.md`](HTTP_STATUS_CODES.md) — API response codes
