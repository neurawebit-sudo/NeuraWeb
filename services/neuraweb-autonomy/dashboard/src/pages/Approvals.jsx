import React, { useState } from 'react';
import { useData } from '../hooks/useData';
import { useWS } from '../hooks/useWS';
import { post } from '../utils/api';
import Card from '../components/Card';
import Badge from '../components/Badge';
import Button from '../components/Button';

export default function Approvals() {
  const [filter, setFilter] = useState('pending');
  const { data: approvals, refresh } = useData(`/api/approvals${filter ? `?status=${filter}` : ''}`);
  useWS(refresh);

  const decide = async (id, status) => {
    const note = status === 'rejected' ? prompt('Rejection reason (optional):') || '' : '';
    await post(`/api/approvals/${id}/decide`, { status, decision_note: note });
    refresh();
  };

  return (
    <div>
      <h2 style={{ fontSize: '20px', fontWeight: 700, marginBottom: '16px' }}>Approvals</h2>

      <div style={{ display: 'flex', gap: '6px', marginBottom: '14px' }}>
        {['', 'pending', 'approved', 'rejected'].map(s => (
          <button key={s} onClick={() => setFilter(s)} style={{
            fontSize: '11px', padding: '4px 10px', borderRadius: '12px',
            background: filter === s ? 'var(--accent)' : 'var(--bg-card)',
            color: filter === s ? '#fff' : 'var(--text-dim)',
            border: '1px solid var(--border)',
          }}>
            {s || 'All'}
          </button>
        ))}
      </div>

      {(approvals || []).map(a => (
        <Card key={a.id}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
            <div>
              <div style={{ fontSize: '14px', fontWeight: 600 }}>{a.action_description}</div>
              <div style={{ display: 'flex', gap: '6px', marginTop: '4px' }}>
                <Badge status={a.status} />
                <span style={{ fontSize: '11px', color: 'var(--text-dim)' }}>{a.action_type}</span>
              </div>
            </div>
          </div>
          {a.action_payload && Object.keys(a.action_payload).length > 0 && (
            <div style={{ fontSize: '11px', color: 'var(--text-dim)', marginTop: '8px', background: 'var(--bg)',
              padding: '8px', borderRadius: '6px' }}>
              {JSON.stringify(a.action_payload, null, 2)}
            </div>
          )}
          {a.decision_note && (
            <p style={{ fontSize: '12px', color: 'var(--text-dim)', marginTop: '4px' }}>Note: {a.decision_note}</p>
          )}
          {a.status === 'pending' && (
            <div style={{ display: 'flex', gap: '8px', marginTop: '12px' }}>
              <Button variant="success" style={{ flex: 1, fontSize: '13px' }} onClick={() => decide(a.id, 'approved')}>
                Approve
              </Button>
              <Button variant="danger" style={{ flex: 1, fontSize: '13px' }} onClick={() => decide(a.id, 'rejected')}>
                Reject
              </Button>
            </div>
          )}
          <div style={{ fontSize: '10px', color: 'var(--text-dim)', marginTop: '6px' }}>
            {new Date(a.created_at).toLocaleString()}
          </div>
        </Card>
      ))}
      {approvals?.length === 0 && (
        <p style={{ textAlign: 'center', color: 'var(--text-dim)', marginTop: '40px' }}>
          {filter === 'pending' ? 'No pending approvals' : 'No approvals found'}
        </p>
      )}
    </div>
  );
}
