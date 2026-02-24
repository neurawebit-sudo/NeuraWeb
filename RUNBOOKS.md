# NeuraWeb — Runbooks (Dev / Local Docker)

## 0) Prerequisiti (Windows)
- Docker Desktop installato e in esecuzione
- Repo: `C:\Users\tomma\Dev\NeuraWeb\`

Porte attese (da compose):
- neuracore: 8000
- lead-engine: 8001
- automation-hub: 8002
- analytics: 8003
- postgres: 5432
- redis: 6379

---

## 1) Start (cold start)
```powershell
cd C:\Users\tomma\Dev\NeuraWeb
docker compose build
docker compose up -d
docker compose ps
