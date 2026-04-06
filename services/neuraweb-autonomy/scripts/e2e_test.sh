#!/bin/bash
# End-to-end test: exercises the full flow via curl
# Usage: ./scripts/e2e_test.sh [BASE_URL]
set -e

BASE="${1:-http://localhost:8000}"
echo "=== NeuraWeb Autonomy E2E Test ==="
echo "Target: $BASE"

# 1. Health check
echo -e "\n--- Health Check ---"
curl -sf "$BASE/api/health" | python3 -m json.tool

# 2. Login
echo -e "\n--- Login ---"
TOKEN=$(curl -sf "$BASE/api/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@neuraweb.local","password":"admin123"}' \
  | python3 -c "import sys,json; print(json.load(sys.stdin)['access_token'])")
echo "Token: ${TOKEN:0:20}..."

AUTH="Authorization: Bearer $TOKEN"

# 3. List agents
echo -e "\n--- Agents ---"
curl -sf "$BASE/api/agents" -H "$AUTH" | python3 -m json.tool

# 4. Create a task (research type - will be auto-routed by orchestrator)
echo -e "\n--- Create Task ---"
TASK=$(curl -sf "$BASE/api/tasks" \
  -H "$AUTH" -H "Content-Type: application/json" \
  -d '{"title":"E2E Test: Research Acme Corp","task_type":"research","priority":3,"metadata":{"lead_name":"John Doe","company":"Acme Corp"}}')
TASK_ID=$(echo "$TASK" | python3 -c "import sys,json; print(json.load(sys.stdin)['id'])")
echo "Task created: $TASK_ID"
echo "$TASK" | python3 -m json.tool

# 5. Wait for orchestrator to assign and agent to process
echo -e "\n--- Waiting 15s for agent processing ---"
sleep 15

# 6. Check task status
echo -e "\n--- Task Status After Processing ---"
curl -sf "$BASE/api/tasks/$TASK_ID" -H "$AUTH" | python3 -m json.tool

# 7. Create a task that needs approval (outreach type)
echo -e "\n--- Create Outreach Task (needs approval) ---"
OUTREACH=$(curl -sf "$BASE/api/tasks" \
  -H "$AUTH" -H "Content-Type: application/json" \
  -d '{"title":"E2E Test: Send proposal to BigCo","task_type":"outreach","priority":2,"metadata":{"action_type":"outbound_message","lead_name":"Jane Smith","company":"BigCo"}}')
OUTREACH_ID=$(echo "$OUTREACH" | python3 -c "import sys,json; print(json.load(sys.stdin)['id'])")
echo "Outreach task created: $OUTREACH_ID"

echo -e "\n--- Waiting 10s for approval request ---"
sleep 10

# 8. Check pending approvals
echo -e "\n--- Pending Approvals ---"
APPROVALS=$(curl -sf "$BASE/api/approvals?status=pending" -H "$AUTH")
echo "$APPROVALS" | python3 -m json.tool
APPROVAL_ID=$(echo "$APPROVALS" | python3 -c "import sys,json; a=json.load(sys.stdin); print(a[0]['id'] if a else 'none')" 2>/dev/null || echo "none")

# 9. Approve it
if [ "$APPROVAL_ID" != "none" ]; then
  echo -e "\n--- Approving ---"
  curl -sf "$BASE/api/approvals/$APPROVAL_ID/decide" \
    -H "$AUTH" -H "Content-Type: application/json" \
    -d '{"status":"approved","decision_note":"E2E test approval"}' | python3 -m json.tool
fi

# 10. Check audit logs
echo -e "\n--- Recent Audit Logs ---"
curl -sf "$BASE/api/logs?limit=10" -H "$AUTH" | python3 -m json.tool

# 11. Test webhook ingestion
echo -e "\n--- Webhook Ingestion ---"
curl -sf "$BASE/api/webhooks/ingest" \
  -H "Content-Type: application/json" \
  -d '{"source":"e2e-test","event_type":"new_lead","data":{"name":"Webhook Lead","email":"wh@test.com"}}' | python3 -m json.tool

# 12. Create a lead
echo -e "\n--- Create Lead ---"
curl -sf "$BASE/api/leads" \
  -H "$AUTH" -H "Content-Type: application/json" \
  -d '{"name":"E2E Test Lead","email":"e2e@test.com","company":"TestCo","source":"manual"}' | python3 -m json.tool

# 13. Final task stats
echo -e "\n--- Task Stats ---"
curl -sf "$BASE/api/tasks/stats" -H "$AUTH" | python3 -m json.tool

echo -e "\n=== E2E Test Complete ==="
