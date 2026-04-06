import React, { useState } from 'react';
import { useData } from '../hooks/useData';
import { post, patch } from '../utils/api';
import Card from '../components/Card';
import Badge from '../components/Badge';
import Button from '../components/Button';

export default function Leads() {
  const [filter, setFilter] = useState('');
  const { data: leads, refresh } = useData(`/api/leads${filter ? `?status=${filter}` : ''}`);
  const { data: stats } = useData('/api/leads/stats');
  const [showCreate, setShowCreate] = useState(false);
  const [form, setForm] = useState({ name: '', email: '', company: '', source: 'manual' });

  const createLead = async (e) => {
    e.preventDefault();
    await post('/api/leads', form);
    setShowCreate(false);
    setForm({ name: '', email: '', company: '', source: 'manual' });
    refresh();
  };

  const updateStatus = async (id, status) => {
    await patch(`/api/leads/${id}`, { status });
    refresh();
  };

  const statuses = ['', 'new', 'contacted', 'qualified', 'proposal', 'won', 'lost'];
  const leadStatuses = ['new', 'contacted', 'qualified', 'proposal', 'won', 'lost'];

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px' }}>
        <h2 style={{ fontSize: '20px', fontWeight: 700 }}>Leads / CRM</h2>
        <Button style={{ fontSize: '13px', padding: '8px 14px' }} onClick={() => setShowCreate(!showCreate)}>+ New</Button>
      </div>

      {/* Pipeline Stats */}
      {stats && (
        <div style={{ display: 'flex', gap: '6px', overflowX: 'auto', marginBottom: '14px', paddingBottom: '4px' }}>
          {Object.entries(stats).map(([s, count]) => (
            <div key={s} onClick={() => setFilter(s)} style={{
              fontSize: '11px', padding: '6px 10px', borderRadius: '8px', cursor: 'pointer',
              background: 'var(--bg-card)', border: '1px solid var(--border)', textAlign: 'center', minWidth: '60px',
            }}>
              <div style={{ fontWeight: 700, fontSize: '16px' }}>{count}</div>
              <div style={{ color: 'var(--text-dim)' }}>{s}</div>
            </div>
          ))}
        </div>
      )}

      {/* Filter */}
      <div style={{ display: 'flex', gap: '6px', overflowX: 'auto', marginBottom: '14px' }}>
        {statuses.map(s => (
          <button key={s} onClick={() => setFilter(s)} style={{
            fontSize: '11px', padding: '4px 10px', borderRadius: '12px', whiteSpace: 'nowrap',
            background: filter === s ? 'var(--accent)' : 'var(--bg-card)',
            color: filter === s ? '#fff' : 'var(--text-dim)',
            border: '1px solid var(--border)',
          }}>{s || 'All'}</button>
        ))}
      </div>

      {/* Create */}
      {showCreate && (
        <Card>
          <form onSubmit={createLead}>
            <input placeholder="Name" value={form.name} onChange={e => setForm({ ...form, name: e.target.value })} required
              style={{ marginBottom: '8px' }} />
            <input placeholder="Email" type="email" value={form.email} onChange={e => setForm({ ...form, email: e.target.value })}
              style={{ marginBottom: '8px' }} />
            <input placeholder="Company" value={form.company} onChange={e => setForm({ ...form, company: e.target.value })}
              style={{ marginBottom: '10px' }} />
            <div style={{ display: 'flex', gap: '8px' }}>
              <Button type="submit" style={{ flex: 1 }}>Add Lead</Button>
              <Button variant="ghost" type="button" onClick={() => setShowCreate(false)} style={{ flex: 1 }}>Cancel</Button>
            </div>
          </form>
        </Card>
      )}

      {/* List */}
      {(leads || []).map(l => (
        <Card key={l.id}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
            <div>
              <div style={{ fontSize: '14px', fontWeight: 600 }}>{l.name}</div>
              <div style={{ fontSize: '12px', color: 'var(--text-dim)' }}>
                {l.company && `${l.company} · `}{l.email}
              </div>
              <div style={{ display: 'flex', gap: '6px', alignItems: 'center', marginTop: '4px' }}>
                <Badge status={l.status} />
                <span style={{ fontSize: '11px', color: 'var(--text-dim)' }}>Score: {l.score}</span>
                <span style={{ fontSize: '11px', color: 'var(--text-dim)' }}>via {l.source}</span>
              </div>
            </div>
          </div>
          <div style={{ display: 'flex', gap: '4px', marginTop: '8px', overflowX: 'auto' }}>
            {leadStatuses.map(s => (
              <button key={s} onClick={() => updateStatus(l.id, s)} style={{
                fontSize: '10px', padding: '2px 6px', borderRadius: '4px', whiteSpace: 'nowrap',
                background: l.status === s ? 'var(--accent)' : 'transparent',
                color: l.status === s ? '#fff' : 'var(--text-dim)',
                border: '1px solid var(--border)',
              }}>{s}</button>
            ))}
          </div>
        </Card>
      ))}
    </div>
  );
}
