# Architecture (MVP)

## Goals
- Modular services (independently deployable)
- Shared schemas and event model
- Observability: logs + metrics-ready endpoints
- Secure-by-default (auth planned, secrets via env)

## Services
### 1) NeuraCore (gateway + orchestrator)
- Routes requests to modules
- Owns high-level orchestration
- Provides unified API surface for clients (web/app)

### 2) Lead Engine
- Lead capture endpoints
- Qualification flow engine (step-by-step)
- Emits events: lead_created, lead_qualified, lead_scored

### 3) Automation Hub
- Workflow definitions (YAML/JSON)
- Job runner (queue-backed later)
- Action adapters: webhook, email, crm, calendar (stubs now)

### 4) Analytics
- Event ingestion
- Simple aggregation endpoints
- Later: dashboards + warehouse integration

## Event model (shared)
All services publish/consume events using the shared package:
- event_id, type, ts
- actor (user/system)
- payload (typed)

MVP uses HTTP calls + in-memory stubs.
Next step: introduce Redis Streams / Kafka / NATS (decision later).
