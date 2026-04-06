import React from 'react';
import Card from '../components/Card';
import { getUser } from '../utils/api';

export default function Settings() {
  const user = getUser();

  return (
    <div>
      <h2 style={{ fontSize: '20px', fontWeight: 700, marginBottom: '16px' }}>Settings</h2>

      <Card>
        <h3 style={{ fontSize: '14px', fontWeight: 600, marginBottom: '12px' }}>Account</h3>
        <div style={{ fontSize: '13px', marginBottom: '8px' }}>
          <span style={{ color: 'var(--text-dim)' }}>Email: </span>{user?.email}
        </div>
        <div style={{ fontSize: '13px' }}>
          <span style={{ color: 'var(--text-dim)' }}>Role: </span>{user?.role}
        </div>
      </Card>

      <Card>
        <h3 style={{ fontSize: '14px', fontWeight: 600, marginBottom: '12px' }}>System Info</h3>
        <div style={{ fontSize: '12px', color: 'var(--text-dim)', lineHeight: 1.8 }}>
          <div>Backend: FastAPI + PostgreSQL + Redis</div>
          <div>Dashboard: React + Vite</div>
          <div>Agent Framework: Claude Agent SDK (adapter mode)</div>
          <div>Version: 0.1.0</div>
        </div>
      </Card>

      <Card>
        <h3 style={{ fontSize: '14px', fontWeight: 600, marginBottom: '12px' }}>What is Real vs Adapter</h3>
        <div style={{ fontSize: '12px', lineHeight: 1.8 }}>
          <div style={{ color: 'var(--success)' }}>
            <strong>REAL:</strong> Task CRUD, assignment, state machine, approval queue, audit logs,
            health checks, WebSocket live updates, JWT auth, scheduler, retry logic, dashboard UI
          </div>
          <div style={{ color: 'var(--warning)', marginTop: '8px' }}>
            <strong>ADAPTER/STUB:</strong> Claude Agent SDK calls (mock processor in local dev),
            external CRM integrations, email/SMS outbound delivery, lead enrichment APIs
          </div>
        </div>
      </Card>

      <Card>
        <h3 style={{ fontSize: '14px', fontWeight: 600, marginBottom: '12px' }}>API Endpoints</h3>
        <div style={{ fontSize: '11px', color: 'var(--text-dim)', fontFamily: 'monospace', lineHeight: 2 }}>
          <div>POST /api/auth/login</div>
          <div>GET  /api/tasks</div>
          <div>POST /api/tasks</div>
          <div>PATCH /api/tasks/:id</div>
          <div>POST /api/tasks/:id/retry</div>
          <div>GET  /api/agents</div>
          <div>PATCH /api/agents/:id</div>
          <div>GET  /api/approvals</div>
          <div>POST /api/approvals/:id/decide</div>
          <div>GET  /api/leads</div>
          <div>POST /api/leads</div>
          <div>GET  /api/health</div>
          <div>POST /api/heartbeat</div>
          <div>POST /api/webhooks/ingest</div>
          <div>GET  /api/logs</div>
          <div>WS   /ws</div>
        </div>
      </Card>
    </div>
  );
}
