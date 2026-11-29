# Service Monitor

An asynchronous two-person project for monitoring services, recording health checks, tracking incidents, and presenting service status through a React dashboard.

## Team Members

| Role | Team member |
| --- | --- |
| Workload A owner | Samuel Salazar |
| Workload B owner | Thet Paing Htoo |

## Collaboration and branch workflow

Samuel Salazar is Person A and owns the main, essential workload. Thet Paing Htoo is Person B and owns the remaining workload. The split is based on deliverables rather than frontend/backend roles.

Each section must be completed on its own branch and submitted as a pull request. Before every merge into `main`:

1. The branch owner lists what changed.
2. The branch owner provides test output and a working preview or API test version.
3. The project owner reviews the result and requests any changes.
4. The branch is merged only after explicit approval.

Work is asynchronous. Person B’s workload remains separate and untouched while Person A completes the main workload. No branch is silently merged.

Recommended branches:

- `codex/person-a-foundation`
- `codex/person-a-monitoring`
- `codex/person-a-alerts`
- `codex/person-b-follow-up`

## Task Assignments

### Workload A — Samuel Salazar

**Main and essential workload**

Samuel owns the essential work required to make the complete first prototype usable: setup, data models, API routes, monitoring, incidents, scheduled checks, alerts, quality checks, and documentation.

#### Backend Setup

From the repository root:

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload
```

The API is available at `http://localhost:8000`, with interactive documentation at `http://localhost:8000/docs`. Set `DISCORD_WEBHOOK_URL` in `backend/.env` to enable Discord down and recovery notifications. Keep webhook credentials out of Git and rotate any webhook that has been exposed publicly.

Run the backend test suite from `backend` with:

```powershell
pytest
```

#### Initial Setup

- [x] Create the FastAPI project
- [x] Create the Python virtual environment
- [x] Add environment-variable settings
- [x] Add CORS for the React development server
- [x] Add basic error handling
- [x] Confirm the `/`, `/health`, and `/docs` endpoints work

#### Database

- [x] Install SQLAlchemy
- [x] Create the SQLite database engine and session dependency
- [x] Create the `Service` model
- [x] Create the `HealthCheck` model
- [x] Create the `Incident` model
- [x] Initialize the SQLite database tables

Database migrations are not required for the first prototype. SQLite tables are initialized with SQLAlchemy when the backend starts.

#### API Routes

- [x] Create `POST /api/services`
- [x] Create `GET /api/services`
- [x] Create `GET /api/services/{id}`
- [x] Create `PATCH /api/services/{id}`
- [x] Create `DELETE /api/services/{id}`
- [x] Create `POST /api/services/{id}/check`
- [x] Create `GET /api/services/{id}/history`
- [x] Create `GET /api/incidents`

#### Monitoring Engine

- [x] Create the HTTP health-check service using HTTPX
- [x] Measure response time
- [x] Record HTTP status codes
- [x] Handle timeouts and connection errors
- [x] Create the status enum
- [x] Implement `HEALTHY`, `DEGRADED`, and `DOWN` rules
- [x] Track consecutive failures
- [x] Create incidents when a service goes down
- [x] Close incidents when a service recovers
- [x] Calculate downtime

#### Background Work and Alerts

- [x] Create the scheduled-check job
- [x] Check only services that are enabled and due for a check
- [x] Prevent duplicate alerts for the same incident
- [x] Connect a Slack or Discord webhook
- [x] Send a down notification
- [x] Send a recovery notification

#### Backend Quality

- [x] Test successful responses
- [x] Test slow responses
- [x] Test timeouts
- [x] Test repeated failures
- [x] Test recovery behavior
- [x] Test incident creation and resolution
- [x] Document backend setup instructions

### Workload B — Thet Paing Htoo

**Remaining follow-up workload**

Thet owns the remaining improvements and deliverables after Workload A is complete. This section is intentionally left untouched while Samuel completes the main workload.

#### Follow-up deliverables

- [ ] Review the completed Workload A prototype
- [ ] Improve the user interface and presentation
- [ ] Add remaining project polish and supporting deliverables
- [ ] Extend tests where needed
- [ ] Document Workload B setup and results

## API Contract

The backend and frontend must agree on request and response formats before implementation. The shared contract is maintained in `docs/api-contract.md`.

### Example service request

```json
{
  "name": "Example API",
  "url": "https://example.com/health",
  "interval_seconds": 60,
  "timeout_seconds": 10,
  "slow_response_ms": 1000,
  "enabled": true
}
```

## Security

Never commit `.env` files, webhook URLs, API keys, or other credentials. Use `.env.example` for safe configuration documentation only.
