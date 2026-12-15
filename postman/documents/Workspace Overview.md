# BE106 Flask Bills API Workspace

## Purpose
Git-native Postman workspace for the BE106 Flask bills API. Requests mirror `api_testing.http`, plus bills coverage.

## Contents

### Collection: BE106 Flask Bills API
- **Public** — Health check
- **Auth Register** — success + validation failures (400/409), including password too long (max 100)
- **Auth Login** — success (stores `userToken`) + bad credentials (401)
- **Users** — protected-test, get/update me (Bearer `userToken`)
- **AuthZ** — admin ping + intentional denial cases (403/401)
- **Bills** — list/create/get/update/delete + title/category too-long (400) + GET ownership ATTACK (Bearer `userToken`)

### Environment: BE106 Local Dev
- `baseUrl` — `http://127.0.0.1:5000`
- `userToken` / `adminToken` — secret placeholders; do not commit real JWTs

## Getting started
1. Start Flask on port 5000.
2. Select **BE106 Local Dev**.
3. Run Health → Register success → Login success.
4. Run Users / Bills / AuthZ cases as needed.
5. For admin ping (200), paste an admin JWT into `adminToken` locally.

## What this workspace can't do
- **No admin user bootstrap** — nothing here creates an admin or fills `adminToken`; Admin ping (200) needs a real admin JWT you mint outside this collection.
- **No multi-user isolation suite in one click** — Bills ATTACK get-other-user’s-bill expects `billId` owned by someone else and `userToken` for the non-owner; mint those with two logins/POSTs separately.
- **Tokens are not durable secrets** — Login writes `userToken` only in the local runtime/environment; do not push or commit filled JWTs.
- **Local-only target** — `baseUrl` points at `127.0.0.1:5000`; this is not a production or staging contract check.
