# Automation Hub

FastAPI service for NeuraWeb.

## Run (Docker)
This service is started by the root `docker compose up --build`.

## Run (Local)
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8002
```
