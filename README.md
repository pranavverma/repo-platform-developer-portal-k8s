# Developer Portal API — Platform Engineering

An internal backend service for platform engineering teams. Provides a unified API
to register and discover services, track deployment history, manage per-environment
configuration, and inspect live Kubernetes cluster state — all in one place.

The Kubernetes integration degrades gracefully: if no cluster is reachable the
portal still runs fully, with cluster-specific fields returning empty values.

---

## What it does

```
┌─────────────────────────────────────────────────────────┐
│                  Developer Portal API                    │
│                                                         │
│  Service Catalog     ──►  register / discover services  │
│  Deployment Tracker  ──►  trigger / track deployments   │
│  Config Store        ──►  per-service env configs        │
│  Dashboard           ──►  platform-wide overview        │
│  K8s Integration     ──►  live pod + cluster health     │
└─────────────────────────────────────────────────────────┘
         │                          │
    SQLite / PostgreSQL        Kubernetes API
    (service of record)        (runtime state)
```

---

## Quick start

```bash
python -m venv venv
source venv/bin/activate     # Windows: venv\Scripts\activate
pip install -r requirements.txt

# optional: copy and edit .env
cp .env.example .env

# seed demo data, then start
python scripts/seed.py
uvicorn src.api.main:app --reload
```

Interactive docs: `http://localhost:8000/docs`

---

## Docker Compose (with PostgreSQL)

```bash
docker compose up
```

This starts a PostgreSQL container and the API server. The API is available
on port 8000. K8s integration is disabled in this mode by default — set
`K8S_ENABLED=true` in the compose environment if your machine has a kubeconfig.

---

## API reference

### Services

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/services/` | List all registered services |
| `POST` | `/services/` | Register a new service |
| `GET` | `/services/{id}` | Get service details |
| `PUT` | `/services/{id}` | Update service metadata |
| `DELETE` | `/services/{id}` | Remove from catalog |
| `GET` | `/services/{id}/health` | Live health from Kubernetes |

### Deployments

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/services/{id}/deployments` | Deployment history |
| `POST` | `/services/{id}/deploy` | Trigger a deployment |
| `GET` | `/deployments/{id}` | Get deployment detail |
| `PATCH` | `/deployments/{id}/status` | Update deployment status |

### Configuration

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/services/{id}/config/{env}` | Get all config keys for an environment |
| `PUT` | `/services/{id}/config/{env}` | Set (upsert) config key-value pairs |

### Platform

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/dashboard` | Service counts, status breakdown, recent deployments |
| `GET` | `/cluster` | Kubernetes cluster summary (nodes, namespaces) |

---

## Example requests

**Register a service**
```bash
curl -X POST http://localhost:8000/services/ \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Payment Service",
    "team": "fintech",
    "language": "Go",
    "k8s_namespace": "payments",
    "repo_url": "https://github.com/example/payment-service"
  }'
```

**Trigger a deployment**
```bash
curl -X POST http://localhost:8000/services/{id}/deploy \
  -H "Content-Type: application/json" \
  -d '{"version": "v2.3.1", "environment": "production", "triggered_by": "ci-pipeline"}'
```

**Set environment config**
```bash
curl -X PUT http://localhost:8000/services/{id}/config/production \
  -H "Content-Type: application/json" \
  -d '{"configs": {"LOG_LEVEL": "WARN", "TIMEOUT_MS": "5000"}}'
```

**Get dashboard**
```bash
curl http://localhost:8000/dashboard
```
```json
{
  "total_services": 4,
  "status_breakdown": {"active": 2, "degraded": 1, "inactive": 0, "unknown": 1},
  "recent_deployments": [...],
  "cluster": {"connected": true, "total_nodes": 3, "ready_nodes": 3}
}
```

---

## Configuration

| Env var | Default | Description |
|---------|---------|-------------|
| `DATABASE_URL` | `sqlite:///./portal.db` | Any SQLAlchemy-compatible URL |
| `K8S_ENABLED` | `true` | Set to `false` to skip K8s connection attempt |
| `API_DEBUG` | `false` | Enable FastAPI debug mode |

PostgreSQL URL format: `postgresql://user:pass@host:5432/dbname`
(requires `psycopg2-binary` — uncomment in `requirements.txt`)

---

## Running tests

```bash
pip install pytest pytest-mock
pytest tests/ -v
```

Tests use an in-memory SQLite database and mock the Kubernetes client,
so they run fully offline with no infrastructure.

---

## Project layout

```
├── Dockerfile
├── docker-compose.yml
├── scripts/
│   └── seed.py              Demo data loader
├── src/
│   ├── core/
│   │   ├── base.py          SQLAlchemy DeclarativeBase
│   │   ├── config.py        pydantic-settings (reads .env)
│   │   └── database.py      Engine, session, table creation
│   ├── models/              SQLAlchemy ORM models
│   ├── schemas/             Pydantic request/response models
│   ├── repositories/        Database access layer (no business logic)
│   ├── services/
│   │   ├── catalog.py       Business logic (health derivation, dashboard)
│   │   └── k8s_client.py    Kubernetes wrapper (graceful fallback)
│   └── api/
│       ├── deps.py          FastAPI dependencies (K8s singleton injection)
│       ├── main.py          App factory, lifespan, router registration
│       └── routes/          services, deployments, configs, dashboard
└── tests/
    ├── test_catalog.py      Business logic (mocked K8s)
    └── test_routes.py       Full API tests (in-memory SQLite)
```

---

## Extending this

- **Auth** — add OAuth2/JWT middleware so teams can only modify their own services
- **Webhook notifications** — emit Slack/Teams messages on deployment status changes
- **Metrics** — expose a `/metrics` endpoint in Prometheus format aggregating pod
  counts and deployment success rates
- **Audit log** — record who changed what and when, queryable per service
