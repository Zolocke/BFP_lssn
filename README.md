# Backend Flask Project

This is a Flask API for tracking bills. A Flask API is a small web program. Other programs can talk to it.

Clone first: `git clone https://github.com/Zolocke/BFP_lssn.git` then `cd BFP_lssn`.

## Run with Docker Compose

You need Docker Desktop open. Docker is a tool that runs the app in a box, so you do not install Python by hand.

```bash
cp .env.example .env
docker compose up --build
```

The first command copies a sample settings file. The second command builds and starts the app and the database.

In a second terminal:

```bash
curl http://127.0.0.1:5000/health
```

If it works, you get HTTP 200 and `{"status":"ok"}`. That means the app is running.

Stop with `docker compose down`.

## Environment variables

Environment variables are settings the app reads when it starts. Copying `.env.example` to `.env` is enough for a local run. Sample values:

```
FLASK_CONFIG=development
JWT_SECRET=change-me
POSTGRES_USER=bills
POSTGRES_PASSWORD=change-me
POSTGRES_DB=bills
DATABASE_URL=postgresql+psycopg2://bills:change-me@db:5432/bills
```

You can change `JWT_SECRET` and `POSTGRES_PASSWORD`. Leave the database host as `db`. Do not commit `.env`.

## API

A person can register and login. Login gives a JWT. A JWT is a secret pass that proves who you are.

CRUD on bills means you can create, read, update, and delete your own bills. Another user's bill is refused.

See [`PROJECT_SUMMARY.md`](PROJECT_SUMMARY.md) for a short recap. Try calls with [`api_testing.http`](api_testing.http) or [`postman/`](postman/).

## See also

- [`PROJECT_SUMMARY.md`](PROJECT_SUMMARY.md) — short recap of the project
- [`HTTP_STATUS_CODES.md`](HTTP_STATUS_CODES.md) — what the reply numbers mean
