import React from 'react';
import { useData } from '../hooks/useData';
import { useWS } from '../hooks/useWS';
import { patch } from '../utils/api';
import Card from '../components/Card';
import Badge from '../components/Badge';
import Button from '../components/Button';

export default function Agents() {
  const { data: agents, refresh } = useData('/api/agents');
  useWS(refresh);

  const toggleAgent = async (agent) => {
    await patch(`/api/agents/${agent.id}`, { is_enabled: !agent.is_enabled });
    refresh();
  };

  return (
    <div>
      <h2 style={{ fontSize: '20px', fontWeight: 700, marginBottom: '16px' }}>Agents</h2>
      {(agents || []).map(a => (
        <Card key={a.id}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
            <div>
              <div style={{ fontSize: '15px', fontWeight: 600, marginBottom: '4px' }}>{a.name}</div>
              <Badge status={a.status} />
              {!a.is_enabled && <span style={{ marginLeft: '6px', fontSize: '11px', color: 'var(--text-dim)' }}>(disabled)</span>}
            </div>
            <Button
              variant={a.is_enabled ? 'danger' : 'success'}
              style={{ fontSize: '12px', padding: '6px 12px' }}
              onClick={() => toggleAgent(a)}
            >
              {a.is_enabled ? 'Disable' : 'Enable'}
            </Button>
          </div>
          <p style={{ fontSize: '12px', color: 'var(--text-dim)', marginTop: '8px' }}>{a.description}</p>
          <div style={{ display: 'flex', gap: '6px', flexWrap: 'wrap', marginTop: '8px' }}>
            {(a.capabilities || []).map((c, i) => (
              <span key={i} style={{
                fontSize: '10px', padding: '2px 6px', borderRadius: '4px',
                background: 'var(--bg)', color: 'var(--text-dim)', border: '1px solid var(--border)',
              }}>{c}</span>
            ))}
          </div>
        </Card>
      ))}
    </div>
  );
}
