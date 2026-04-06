#!/bin/bash
# Quick start script for neuraweb-autonomy
set -e

cd "$(dirname "$0")/.."

echo "=== NeuraWeb Autonomy - Starting ==="

# Copy env if needed
if [ ! -f .env ]; then
  echo "Creating .env from .env.example..."
  cp .env.example .env
fi

# Build and start
echo "Building and starting containers..."
docker compose up --build -d

echo ""
echo "Waiting for services to be healthy..."
sleep 5

# Seed data
echo "Seeding demo data..."
docker compose exec -T backend python -m app.seed 2>/dev/null || echo "(Seed may already exist)"

echo ""
echo "=== NeuraWeb Autonomy is running ==="
echo ""
echo "  Dashboard:  http://localhost:3000"
echo "  API:        http://localhost:8000"
echo "  API Docs:   http://localhost:8000/docs"
echo ""
echo "  Login: admin@neuraweb.local / admin123"
echo ""
echo "  Logs: docker compose logs -f backend"
echo "  Stop: docker compose down"
echo ""
