#!/usr/bin/env bash
set -euo pipefail

curl -s http://localhost:8000/health | jq .
curl -s http://localhost:8001/health | jq .
curl -s http://localhost:8002/health | jq .
curl -s http://localhost:8003/health | jq .

echo "OK: all services healthy"
