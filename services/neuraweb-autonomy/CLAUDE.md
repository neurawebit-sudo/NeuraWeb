# neuraweb-autonomy

Autonomous AI operations system for NeuraWeb.

## Architecture

- **Backend**: Python FastAPI at `backend/` — REST + WebSocket API, agent orchestration, task scheduling
- **Dashboard**: React SPA at `dashboard/` — mobile-first, connects to backend via REST/WS
- **Database**: PostgreSQL for persistence
- **Queue/Cache**: Redis for task queues, pub/sub, caching
- **Agents**: Python worker processes using Claude Agent SDK (adapter pattern for local dev)

## Running

```bash
cd services/neuraweb-autonomy
cp .env.example .env
docker compose up --build
```

Dashboard: http://localhost:3000
API: http://localhost:8000
API docs: http://localhost:8000/docs

## Key Commands

```bash
# Run backend tests
docker compose exec backend pytest

# Seed database
docker compose exec backend python -m app.seed

# View logs
docker compose logs -f backend

# Run a single agent worker
docker compose exec backend python -m app.workers.orchestrator
```

## Code Conventions

- Backend uses async SQLAlchemy with PostgreSQL
- All API routes in `backend/app/api/`
- Models in `backend/app/models/`
- Agent workers in `backend/app/workers/`
- Services (business logic) in `backend/app/services/`
- Dashboard components in `dashboard/src/components/`
- Dashboard pages in `dashboard/src/pages/`

## Real vs Adapter Status

- **REAL**: Task CRUD, assignment, state machine, approval queue, audit logs, health checks, WebSocket streaming, auth, scheduler, dashboard UI
- **ADAPTER/STUB**: Claude Agent SDK calls (uses mock processor in local dev), external CRM integrations, email/SMS outbound
