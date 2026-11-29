# Service Monitor API

## Setup

From the repository root, run:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload
```

The API runs at `http://localhost:8000`. Interactive documentation is available at `http://localhost:8000/docs`.

Run the backend tests from the `backend` directory:

```powershell
pytest
```

## Configuration

Set `DISCORD_WEBHOOK_URL` in `backend/.env` to enable down and recovery notifications. Never commit `.env` or webhook credentials.

## API endpoints

- `GET /` — API status.
- `GET /health` — health status.
- `POST /api/services` — create a monitored service.
- `GET /api/services` — list services.
- `GET /api/services/{id}` — retrieve one service.
- `PATCH /api/services/{id}` — update a service.
- `DELETE /api/services/{id}` — delete a service.
- `POST /api/services/{id}/check` — run a manual health check.
- `GET /api/services/{id}/history` — retrieve health-check history.
- `GET /api/incidents` — list incidents; use `?active=true` or `?active=false` to filter.

Scheduled checks are available through `app.scheduler.run_scheduled_checks`. A production deployment can call this function from its preferred scheduler.
