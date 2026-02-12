# Contributing to NeuraWeb

## Principles
- Build **real** value: clear flows, observable behavior, minimal magic.
- Prefer **small PRs** with tests and docs.
- Security & privacy by default.

## Dev setup (local)
- Python 3.11+
- Docker + Compose

### Run everything with Docker
```bash
cp .env.example .env
docker compose up --build
```

### Run one service locally
```bash
cd services/neuracore
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

## Commit style
- `feat:` new feature
- `fix:` bug fix
- `docs:` docs only
- `chore:` tooling

## Issues
Open an issue describing:
- What you want to achieve
- Expected behavior
- Acceptance criteria
