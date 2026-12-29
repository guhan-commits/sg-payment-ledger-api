# SG Payment Ledger API

A portfolio prototype: a FastAPI service simulating a Singapore payment ledger and exception flagging for **FAST** and **GIRO** rails. It is **Phase 1** of a three-phase AI architect portfolio, to be followed by a MAS Compliance RAG Assistant and a Transaction Orchestrator.

> **Compliance Notice:** This is a standalone personal portfolio project built with synthetic data only. No employer, client, or production banking data is used or referenced.

---

## Key Features

* **Money validation:** Amounts use Python `Decimal`, must be positive and allow at most 2 decimal places.
* **High-value flagging:** Payments above SGD 50,000 are set to `PENDING_HITL` (human-in-the-loop), whatever status the caller sends. Exactly SGD 50,000.00 is not flagged.
* **Duplicate protection:** `tx_id` is unique. A repeated submission returns `409 Conflict`, including when the database constraint catches it at save time.
* **Exception records:** Stores ISO 20022 style reason codes (e.g. `AC01`, `AM04`) with a free-text reason.
* **API key authentication:** `/payments` endpoints require an `X-API-Key` header matching `LEDGER_API_KEY`. There is no default key, so the app will not start without one. `/health` is open.
* **Automated tests:** `pytest` suite on an in-memory SQLite database.
* **Container:** `python:3.12-slim` image running as a non-root user, with a health check.

---

## Tech Stack

FastAPI, Uvicorn, Pydantic, SQLAlchemy, SQLite, Pytest, Docker

---

## API Endpoints

| Method | Endpoint | API key | Description |
| :--- | :--- | :---: | :--- |
| `GET` | `/health` | No | Service status (`200 OK`). |
| `POST` | `/payments` | Yes | Record a payment (`201`; `409` duplicate; `422` invalid input). |
| `GET` | `/payments/exceptions` | Yes | List payments in `EXCEPTION` or `PENDING_HITL`. |
| `GET` | `/payments/exceptions/highest` | Yes | Highest-value payment in those states. |

---

## Local Setup

```bash
pip install -r requirements.txt
```

Set the API key (use your own value):

```bash
# Windows Command Prompt
set LEDGER_API_KEY=my-local-key

# PowerShell
$env:LEDGER_API_KEY="my-local-key"

# macOS / Linux
export LEDGER_API_KEY=my-local-key
```

Start the server, then open `http://localhost:8000/docs`:

```bash
python -m uvicorn app.main:app --reload
```

Run the tests (they set their own test key):

```bash
python -m pytest -v
```

Run with Docker:

```bash
docker build -t sg-payment-ledger-api .
docker run -p 8000:8000 -e LEDGER_API_KEY=my-local-key sg-payment-ledger-api
```

---

## Known Limitations

* No approval or rejection workflow for `PENDING_HITL` payments yet.
* A single shared API key; no user identity or roles.
* SQLite has no native decimal type; a production system would use PostgreSQL (not yet tested here).
* No database migrations, structured logging or monitoring.