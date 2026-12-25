# Project summary

This project is a Flask API for tracking bills. A Flask API is a small web program. Other programs can talk to it.

## What it can do

- A person can register. That means they make an account.
- A person can login. That means they sign in.
- After login, they get a JWT. A JWT is a secret pass that proves who they are.
- JWT protection means some pages only work if you show that pass.
- CRUD on bills means you can create, read, update, and delete your own bills.
- There is a health check. It tells you the program is running.

## How it is packed

The app is packed in a Docker image. A Docker image is a box that holds the app and what it needs to run.

Docker Compose starts two boxes together:
- the bills API
- Postgres, which is the database that stores users and bills

## How to run it

You need Docker Desktop open.

Then run these three commands:

```bash
cp .env.example .env
docker compose up --build
curl http://127.0.0.1:5000/health
```

If it works, health says `{"status":"ok"}`.

## Where it lives

The code is on GitHub.

Repo: `Zolocke/BFP_lssn`

Branch: `main`

## What is still open

The app is ready to deploy to any hosting platform that supports Docker. Deploy means putting it on a computer that stays on, so other people can open it. That step is not done yet.
