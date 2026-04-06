import React from 'react';
import { useData } from '../hooks/useData';
import { useWS } from '../hooks/useWS';
import Card from '../components/Card';
import Badge from '../components/Badge';

export default function Health() {
  const { data: health, refresh } = useData('/api/health');
  const { data: logs, refresh: rLogs } = useData('/api/logs?limit=30');
  useWS(() => { refresh(); rLogs(); });

  return (
    <div>
      <h2 style={{ fontSize: '20px', fontWeight: 700, marginBottom: '16px' }}>System Health</h2>

      {health && (
        <>
          {/* Infrastructure */}
          <h3 style={{ fontSize: '14px', color: 'var(--text-dim)', marginBottom: '8px' }}>Infrastructure</h3>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '10px', marginBottom: '20px' }}>
            <Card>
              <div style={{ fontSize: '12px', color: 'var(--text-dim)' }}>PostgreSQL</div>
              <Badge status={health.postgres} />
            </Card>
            <Card>
              <div style={{ fontSize: '12px', color: 'var(--text-dim)' }}>Redis</div>
              <Badge status={health.redis} />
            </Card>
            <Card>
              <div style={{ fontSize: '12px', color: 'var(--text-dim)' }}>Uptime</div>
              <div style={{ fontSize: '18px', fontWeight: 700 }}>{Math.round(health.uptime_seconds / 60)}m</div>
            </Card>
            <Card>
              <div style={{ fontSize: '12px', color: 'var(--text-dim)' }}>Active Agents</div>
              <div style={{ fontSize: '18px', fontWeight: 700 }}>
                {health.agents.filter(a => a.status !== 'offline').length}/{health.agents.length}
              </div>
            </Card>
          </div>

          {/* Agent Status */}
          <h3 style={{ fontSize: '14px', color: 'var(--text-dim)', marginBottom: '8px' }}>Agent Status</h3>
          {health.agents.map(a => (
            <Card key={a.id}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <div>
                  <div style={{ fontSize: '13px', fontWeight: 600 }}>{a.name}</div>
                  <div style={{ fontSize: '11px', color: 'var(--text-dim)' }}>
                    Last heartbeat: {a.last_heartbeat ? new Date(a.last_heartbeat).toLocaleTimeString() : 'Never'}
                  </div>
                </div>
                <Badge status={a.status} />
              </div>
            </Card>
          ))}
        </>
      )}

      {/* Audit Log */}
      <h3 style={{ fontSize: '14px', color: 'var(--text-dim)', marginBottom: '8px', marginTop: '16px' }}>Audit Log</h3>
      <div style={{ maxHeight: '400px', overflow: 'auto' }}>
        {(logs || []).map(l => (
          <div key={l.id} style={{
            padding: '8px 12px', borderBottom: '1px solid var(--border)',
            fontSize: '12px',
          }}>
            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
              <span style={{ color: 'var(--accent)', fontWeight: 500 }}>{l.event_type}</span>
              <span style={{ color: 'var(--text-dim)', fontSize: '10px' }}>
                {new Date(l.created_at).toLocaleTimeString()}
              </span>
            </div>
            <div style={{ color: 'var(--text-dim)', marginTop: '2px' }}>{l.message}</div>
          </div>
        ))}
      </div>
    </div>
  );
}
