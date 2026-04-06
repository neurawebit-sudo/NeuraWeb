# neuraweb-autonomy

Autonomous AI Operations System for NeuraWeb. Production-ready architecture with a mobile-first dashboard, multi-agent orchestration, approval gates, and full audit trail.

## Quick Start

```bash
cd services/neuraweb-autonomy

# Option 1: Use the start script
./scripts/start.sh

# Option 2: Manual
cp .env.example .env
docker compose up --build -d
docker compose exec backend python -m app.seed
```

## Access

| Service      | URL                          |
|-------------|------------------------------|
| Dashboard   | http://localhost:3000         |
| API         | http://localhost:8000         |
| API Docs    | http://localhost:8000/docs    |
| Login       | admin@neuraweb.local / admin123 |

## Architecture

```
┌─────────────┐     ┌──────────────┐     ┌───────────┐
│  Dashboard   │────▶│   Backend    │────▶│ PostgreSQL│
│  (React)     │◀───│  (FastAPI)   │     └───────────┘
│  port 3000   │ WS │  port 8000   │────▶┌───────────┐
└─────────────┘     │              │     │   Redis   │
                    │  ┌──────────┐│     └───────────┘
                    │  │ Workers  ││
                    │  │ ┌────────┤│
                    │  │ │Orchestr││
                    │  │ │Research││
                    │  │ │Offer   ││
                    │  │ │Watchdog││
                    │  │ └────────┘│
                    │  │ Scheduler ││
                    └──┴───────────┘
```

## End-to-End Flow

1. **Create Task** → via dashboard or API
2. **Orchestrator routes** → assigns to appropriate agent based on task_type
3. **Agent processes** → picks up task, transitions to in_progress
4. **Approval gate** → if action is risky (outbound message, delete, etc.), agent requests approval
5. **Human approves/rejects** → via dashboard Approvals screen
6. **Completion** → task marked complete, result stored, audit log entry created
7. **Live updates** → all changes broadcast via WebSocket to dashboard

## Agents

| Agent | Type | Purpose |
|-------|------|---------|
| orchestrator-agent | orchestrator | Routes tasks to agents, coordinates flow |
| research-lead-agent | research-lead | Researches leads, enriches data, scores prospects |
| offer-execution-agent | offer-execution | Drafts proposals, manages outreach (requires approval) |
| ops-watchdog-agent | ops-watchdog | Auto-retries failed tasks, monitors health, detects stale tasks |

## Dashboard Screens

- **Overview** — stats grid, agent status, system health, recent tasks
- **Agents** — list agents, enable/disable, view capabilities
- **Tasks** — CRUD, filter by status, assign to agents, retry failed
- **Approvals** — approve/reject pending actions with notes
- **Leads/CRM** — pipeline management, scoring, status transitions
- **Health** — infrastructure status, agent heartbeats, audit log stream
- **Settings** — account info, system info, API reference

## API Endpoints

```
POST   /api/auth/login          Login
GET    /api/auth/me             Current user

GET    /api/tasks               List tasks (filter: ?status=)
POST   /api/tasks               Create task
GET    /api/tasks/:id           Get task
PATCH  /api/tasks/:id           Update task
POST   /api/tasks/:id/retry     Retry failed task
GET    /api/tasks/stats          Task count by status

GET    /api/agents              List agents
GET    /api/agents/:id          Get agent
PATCH  /api/agents/:id          Update agent (enable/disable)
GET    /api/agents/:id/heartbeats  Agent heartbeat history

GET    /api/approvals           List approvals (filter: ?status=)
POST   /api/approvals           Create approval request
POST   /api/approvals/:id/decide   Approve or reject

GET    /api/leads               List leads (filter: ?status=)
POST   /api/leads               Create lead
PATCH  /api/leads/:id           Update lead
GET    /api/leads/stats          Lead pipeline stats

GET    /api/health              System health check
POST   /api/heartbeat           Agent heartbeat
GET    /api/logs                Audit log (filter: ?event_type=)
POST   /api/webhooks/ingest     Ingest external webhook

WS     /ws                      Live event stream
```

## Test Commands

```bash
# API tests inside container
docker compose exec backend pytest app/tests/ -v

# E2E smoke test (from host)
./scripts/e2e_test.sh

# Check health
curl http://localhost:8000/api/health

# View logs
docker compose logs -f backend
```

## What is Real vs Adapter

### REAL (fully functional)
- Task CRUD with state machine (pending → assigned → in_progress → completed/failed)
- Task assignment and orchestrator routing
- Approval queue with approve/reject decisions
- Audit trail (every action logged)
- Agent heartbeat and health monitoring
- Ops watchdog auto-retry of failed tasks
- Stale task detection
- Task scheduler for recurring tasks
- JWT authentication
- WebSocket live event broadcasting
- Webhook ingestion creating tasks
- Mobile-first responsive dashboard
- Lead/CRM pipeline management
- Docker-based deployment with Postgres + Redis

### ADAPTER/STUB (marked in code)
- **Claude Agent SDK processing** — workers use mock processors that simulate work with delays and random results. In production, replace `process_task()` methods with actual Claude API calls.
- **External CRM integration** — lead data is local only, no sync to external CRM.
- **Email/SMS delivery** — outbound messages are simulated. The approval gate is real, but actual delivery is stubbed.
- **Lead enrichment APIs** — research-lead-agent generates mock enrichment data. Replace with Clearbit/Apollo/similar APIs.

## Stopping

```bash
docker compose down          # stop containers
docker compose down -v       # stop + delete data
```
