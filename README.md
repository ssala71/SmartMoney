# Service Monitor

An asynchronous two-person project for monitoring services, recording health checks, tracking incidents, and presenting service status.

## Team members

| Workload | Team member |
| --- | --- |
| Workload A | Samuel Salazar |
| Workload B | Thet Paing Htoo |

## Workload split

The project is divided into two equal workloads. Each person owns one complete set of deliverables. Neither workload is considered more important than the other.

### Workload A — Samuel Salazar

- [ ] Create the project setup and environment configuration.
- [ ] Define the service, health-check, and incident data models.
- [ ] Implement service creation, listing, editing, and deletion.
- [ ] Implement health checks, status rules, response-time tracking, and history.
- [ ] Add automated tests for the models, service operations, and health-check behavior.
- [ ] Document setup and API usage for the completed work.

#### Completed deliverables

Branch 1: `backendSetup`

The first small deliverable covered the FastAPI application skeleton, environment settings, CORS, basic error handling, `/`, `/health`, `/docs`, and setup tests.

Branch 2: `databaseModels`

The second small deliverable adds SQLAlchemy, the SQLite engine and session dependency, the `Service`, `HealthCheck`, and `Incident` models, automatic table initialization, and database tests. Service routes and monitoring behavior remain deferred to later pull requests.

Branch 3: `serviceRoutes`

The third small deliverable adds service request/response schemas and the `POST`, `GET`, `PATCH`, and `DELETE` service routes with CRUD and validation tests. Health-check execution and incident behavior remain deferred to later pull requests.

Branch 4: `healthChecks`

The fourth small deliverable adds HTTPX health checks, response-time and HTTP-status classification, timeout/connection-error handling, `POST /api/services/{id}/check`, and health-check tests. Incident creation and history endpoints remain deferred to later pull requests.

Branch 5: `healthCheckHistory`

The fifth small deliverable adds `GET /api/services/{id}/history`, newest-first ordering, result limits, missing-service handling, and history tests. Incident tracking remains deferred to the next pull request.

Branch 6: `incidentTracking`

The sixth small deliverable adds incident creation for down transitions, recovery resolution with downtime, `GET /api/incidents`, active/resolved filtering, and incident tests. Scheduled checks and alerts remain deferred to later pull requests.

Branch 7: `scheduledChecks`

The seventh small deliverable adds due-service selection and a callable scheduled-check job that checks only enabled services whose intervals have elapsed. Alert delivery remains deferred to the next pull request.

Branch 8: `serviceAlerts`

The eighth small deliverable adds Discord webhook down/recovery notifications, transition-based duplicate prevention, alert integration for manual and scheduled checks, and alert tests. Final backend quality work remains for the last pull request.

Branch 9: `backendQuality`

The ninth and final Workload A deliverable adds backend setup/API documentation and focused tests for successful responses, slow responses, timeouts, connection errors, repeated failures, recovery, and incident behavior. Workload A is complete after this branch.

### Workload B — Thet Paing Htoo

- [ ] Create the user-facing project layout and navigation.
- [ ] Build the service-management interface and input validation.
- [ ] Build status cards, counters, incident views, and service history views.
- [ ] Add loading, error, empty, and responsive states.
- [ ] Connect the interface to the agreed API contract and test user flows.
- [ ] Document setup and usage for the completed work.

## Shared API contract

Before either workload depends on the other, agree on the request and response formats. Record the contract in `docs/api-contract.md` when implementation begins.

Example service request:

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

## Asynchronous branch and review process

Each person works independently on branches. Split a workload into additional branches when useful, but keep each branch focused on one section.

Every branch name must describe the change it contains using camelCase. Use the format `<descriptiveCamelCaseName>`; avoid generic names such as `test`, `updates`, or `newFeature`.

Suggested branch names:

- `backendSetup`
- `databaseModels`
- `serviceRoutes`
- `healthChecks`
- `interfaceLayout`
- `serviceManagement`
- `statusDashboard`

The branch name should make it possible to understand the change without opening the pull request.

Before every merge into `main`:

1. Open a pull request from the work branch.
2. Explain exactly what changed.
3. Provide test results and a working preview or demonstration.
4. Wait for review and any requested changes.
5. Merge only after explicit approval.

No branch should be merged silently. The project owner must be asked what changed and whether anything needs to be adjusted before each merge.

## Security

Keep credentials, webhook URLs, API keys, and environment files out of Git. Use an example environment file for configuration documentation.
