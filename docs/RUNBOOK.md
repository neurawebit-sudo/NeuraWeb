# Runbook (MVP)

## Start
```bash
cp .env.example .env
docker compose up --build
```

## Verify
- NeuraCore: http://localhost:8000/health
- Lead Engine: http://localhost:8001/health
- Automation Hub: http://localhost:8002/health
- Analytics: http://localhost:8003/health

## Minimal flow (manual)
1) Create lead:
POST http://localhost:8001/v1/leads
{
  "name": "Mario Rossi",
  "email": "mario@example.com",
  "source": "web"
}

2) Qualify lead:
POST http://localhost:8001/v1/qualify
{
  "lead_id": "...",
  "budget": 2000,
  "goal": "automation",
  "timeline_days": 7
}

3) Create workflow:
POST http://localhost:8002/v1/workflows
{
  "name": "Notify on qualified lead",
  "trigger": "lead_qualified",
  "actions": [{"type":"webhook","url":"https://example.com"}]
}

4) Run workflow (stub):
POST http://localhost:8002/v1/run
{
  "workflow_id": "...",
  "event": { ...response from qualify... }
}

5) Track event:
POST http://localhost:8003/v1/events
{
  "type": "lead_qualified",
  "actor": "lead-engine",
  "payload": { ... }
}
