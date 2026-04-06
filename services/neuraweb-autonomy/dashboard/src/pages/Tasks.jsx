import React, { useState } from 'react';
import { useData } from '../hooks/useData';
import { useWS } from '../hooks/useWS';
import { post, patch } from '../utils/api';
import Card from '../components/Card';
import Badge from '../components/Badge';
import Button from '../components/Button';

export default function Tasks() {
  const [filter, setFilter] = useState('');
  const { data: tasks, refresh } = useData(`/api/tasks${filter ? `?status=${filter}` : ''}`);
  const { data: agents } = useData('/api/agents');
  const [showCreate, setShowCreate] = useState(false);
  const [form, setForm] = useState({ title: '', description: '', task_type: 'custom', priority: 5 });
  useWS(refresh);

  const createTask = async (e) => {
    e.preventDefault();
    await post('/api/tasks', form);
    setShowCreate(false);
    setForm({ title: '', description: '', task_type: 'custom', priority: 5 });
    refresh();
  };

  const retryTask = async (id) => {
    await post(`/api/tasks/${id}/retry`);
    refresh();
  };

  const assignTask = async (taskId, agentId) => {
    await patch(`/api/tasks/${taskId}`, { assigned_agent_id: agentId });
    refresh();
  };

  const statuses = ['', 'pending', 'assigned', 'in_progress', 'awaiting_approval', 'completed', 'failed'];

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px' }}>
        <h2 style={{ fontSize: '20px', fontWeight: 700 }}>Tasks</h2>
        <Button style={{ fontSize: '13px', padding: '8px 14px' }} onClick={() => setShowCreate(!showCreate)}>
          + New
        </Button>
      </div>

      {/* Filter */}
      <div style={{ display: 'flex', gap: '6px', overflowX: 'auto', marginBottom: '14px', paddingBottom: '4px' }}>
        {statuses.map(s => (
          <button key={s} onClick={() => setFilter(s)} style={{
            fontSize: '11px', padding: '4px 10px', borderRadius: '12px', whiteSpace: 'nowrap',
            background: filter === s ? 'var(--accent)' : 'var(--bg-card)',
            color: filter === s ? '#fff' : 'var(--text-dim)',
            border: '1px solid var(--border)',
          }}>
            {s || 'All'}
          </button>
        ))}
      </div>

      {/* Create Form */}
      {showCreate && (
        <Card>
          <form onSubmit={createTask}>
            <input placeholder="Task title" value={form.title} onChange={e => setForm({ ...form, title: e.target.value })} required
              style={{ marginBottom: '8px' }} />
            <textarea placeholder="Description" value={form.description} onChange={e => setForm({ ...form, description: e.target.value })}
              style={{ marginBottom: '8px', minHeight: '60px' }} />
            <div style={{ display: 'flex', gap: '8px', marginBottom: '10px' }}>
              <select value={form.task_type} onChange={e => setForm({ ...form, task_type: e.target.value })}>
                <option value="custom">Custom</option>
                <option value="research">Research</option>
                <option value="outreach">Outreach</option>
                <option value="analysis">Analysis</option>
                <option value="ops">Ops</option>
              </select>
              <select value={form.priority} onChange={e => setForm({ ...form, priority: Number(e.target.value) })}>
                {[1,2,3,4,5,6,7,8,9,10].map(p => <option key={p} value={p}>P{p}</option>)}
              </select>
            </div>
            <div style={{ display: 'flex', gap: '8px' }}>
              <Button type="submit" style={{ flex: 1 }}>Create Task</Button>
              <Button variant="ghost" type="button" onClick={() => setShowCreate(false)} style={{ flex: 1 }}>Cancel</Button>
            </div>
          </form>
        </Card>
      )}

      {/* Task List */}
      {(tasks || []).map(t => (
        <Card key={t.id}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
            <div style={{ flex: 1 }}>
              <div style={{ fontSize: '14px', fontWeight: 600 }}>{t.title}</div>
              <div style={{ display: 'flex', gap: '6px', alignItems: 'center', marginTop: '4px' }}>
                <Badge status={t.status} />
                <span style={{ fontSize: '11px', color: 'var(--text-dim)' }}>P{t.priority} · {t.task_type}</span>
              </div>
            </div>
          </div>
          {t.description && <p style={{ fontSize: '12px', color: 'var(--text-dim)', marginTop: '6px' }}>{t.description}</p>}
          {t.error && <p style={{ fontSize: '12px', color: 'var(--danger)', marginTop: '4px' }}>Error: {t.error}</p>}
          {t.result && (
            <div style={{ fontSize: '11px', color: 'var(--text-dim)', marginTop: '6px', background: 'var(--bg)',
              padding: '8px', borderRadius: '6px', maxHeight: '80px', overflow: 'auto' }}>
              {JSON.stringify(t.result, null, 2)}
            </div>
          )}
          <div style={{ display: 'flex', gap: '6px', marginTop: '8px', flexWrap: 'wrap' }}>
            {t.status === 'failed' && t.retry_count < t.max_retries && (
              <Button variant="ghost" style={{ fontSize: '11px', padding: '4px 10px' }} onClick={() => retryTask(t.id)}>
                Retry ({t.retry_count}/{t.max_retries})
              </Button>
            )}
            {t.status === 'pending' && !t.assigned_agent_id && agents && (
              <select
                style={{ fontSize: '11px', padding: '4px 8px', width: 'auto' }}
                defaultValue=""
                onChange={e => e.target.value && assignTask(t.id, e.target.value)}
              >
                <option value="" disabled>Assign to...</option>
                {agents.map(a => <option key={a.id} value={a.id}>{a.name}</option>)}
              </select>
            )}
          </div>
          <div style={{ fontSize: '10px', color: 'var(--text-dim)', marginTop: '6px' }}>
            {new Date(t.created_at).toLocaleString()}
          </div>
        </Card>
      ))}
      {tasks?.length === 0 && (
        <p style={{ textAlign: 'center', color: 'var(--text-dim)', marginTop: '40px' }}>No tasks found</p>
      )}
    </div>
  );
}
