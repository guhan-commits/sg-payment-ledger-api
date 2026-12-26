# SG Payment Ledger API

A production-hardened FastAPI microservice simulating a Singapore payment ledger and exception-handling engine for **FAST** and **GIRO** rails. Built as **Phase 1** of a three-phase Enterprise AI Architect portfolio (followed by a MAS Compliance RAG Assistant and a Transaction Orchestrator).

> **Compliance Notice:** This is a standalone personal portfolio project built with synthetic data only. No employer, client, or production banking data is used or referenced.

---

## Key Features

* **Decimal Monetary Precision:** Uses Python `Decimal` end-to-end (API validation, business logic, persistence assertions) to avoid floating-point rounding defects on SGD amounts.
* **Idempotent Ingestion:** Enforces unique `tx_id` handling on `POST /payments`, returning `409 Conflict` for duplicate submissions.
* **ISO 20022 Exception Modeling:** Tracks payment exceptions (e.g., `AC01`, `AM04`) and supports high-value Human-in-the-Loop (`PENDING_HITL`) escalation routing (e.g., transactions exceeding SGD 50,000).
* **API Key Authentication:** Protects `/payments` endpoints via `X-API-Key` header validation backed by the `LEDGER_API_KEY` environment variable, while keeping `/health` open for orchestrator probes.
* **Automated Testing:** Isolated `pytest` suite using an in-memory SQLite database (`StaticPool`) so tests never mutate local data files.
* **Containerized Runtime:** Multi-stage-friendly `python:3.12-slim` `Dockerfile` running as a non-root user (`appuser`) with a built-in container `HEALTHCHECK`.

---

## Tech Stack

* **API Framework:** FastAPI, Uvicorn, Pydantic
* **Persistence:** SQLAlchemy (SQLite for local/test; PostgreSQL-ready)
* **Testing:** Pytest, FastAPI `TestClient`
* **Containerization:** Docker (`python:3.12-slim`)

---

## API Endpoints

| Method | Endpoint | Auth Required | Description |
| :--- | :--- | :---: | :--- |
| `GET` | `/health` | No | Liveness/readiness probe returning service status (`200 OK`). |
| `POST` | `/payments` | `X-API-Key` | Ingest a payment record (`201 Created`; `409 Conflict` on duplicate `tx_id`). |
| `GET` | `/payments/exceptions` | `X-API-Key` | List payments in `EXCEPTION` or `PENDING_HITL` state. |
| `GET` | `/payments/exceptions/highest` | `X-API-Key` | Retrieve the highest-value exception/HITL payment record. |

---

## Local Setup & Testing

### 1. Install Dependencies
```bash
pip install -r requirements.txt