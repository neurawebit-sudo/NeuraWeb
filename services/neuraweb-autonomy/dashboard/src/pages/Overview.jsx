import React from 'react';
import { useNavigate } from 'react-router-dom';
import { useData } from '../hooks/useData';
import { useWS } from '../hooks/useWS';
import Card from '../components/Card';
import Badge from '../components/Badge';

export default function Overview() {
  const { data: taskStats, refresh: rTasks } = useData('/api/tasks/stats');
  const { data: agents, refresh: rAgents } = useData('/api/agents');
  const { data: approvals, refresh: rApprovals } = useData('/api/approvals?status=pending');
  const { data: tasks } = useData('/api/tasks?limit=5');
  const { data: health } = useData('/api/health');
  const nav = useNavigate();

  useWS(() => { rTasks(); rAgents(); rApprovals(); });

  const stats = taskStats || {};
  const pendingApprovals = approvals?.length || 0;

  return (
    <div>
      <h2 style={{ fontSize: '20px', fontWeight: 700, marginBottom: '16px' }}>Overview</h2>

      {/* Stats Grid */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '10px', marginBottom: '20px' }}>
        <Card onClick={() => nav('/tasks')}>
          <div style={{ fontSize: '24px', fontWeight: 700, color: 'var(--accent)' }}>{stats.pending || 0}</div>
          <div style={{ fontSize: '12px', color: 'var(--text-dim)' }}>Pending Tasks</div>
        </Card>
        <Card onClick={() => nav('/tasks')}>
          <div style={{ fontSize: '24px', fontWeight: 700, color: '#8b5cf6' }}>{stats.in_progress || 0}</div>
          <div style={{ fontSize: '12px', color: 'var(--text-dim)' }}>In Progress</div>
        </Card>
        <Card onClick={() => nav('/approvals')}>
          <div style={{ fontSize: '24px', fontWeight: 700, color: pendingApprovals > 0 ? 'var(--warning)' : 'var(--success)' }}>
            {pendingApprovals}
          </div>
          <div style={{ fontSize: '12px', color: 'var(--text-dim)' }}>Pending Approvals</div>
        </Card>
        <Card onClick={() => nav('/tasks')}>
          <div style={{ fontSize: '24px', fontWeight: 700, color: 'var(--success)' }}>{stats.completed || 0}</div>
          <div style={{ fontSize: '12px', color: 'var(--text-dim)' }}>Completed</div>
        </Card>
      </div>

      {/* Agents */}
      <h3 style={{ fontSize: '15px', fontWeight: 600, marginBottom: '10px', color: 'var(--text-dim)' }}>Agents</h3>
      <div style={{ display: 'flex', gap: '8px', overflowX: 'auto', marginBottom: '20px', paddingBottom: '4px' }}>
        {(agents || []).map(a => (
          <Card key={a.id} onClick={() => nav('/agents')} style={{ minWidth: '140px', flex: '0 0 auto', marginBottom: 0 }}>
            <div style={{ fontSize: '13px', fontWeight: 600, marginBottom: '4px' }}>{a.name.replace('-agent', '')}</div>
            <Badge status={a.status} />
          </Card>
        ))}
      </div>

      {/* System Health */}
      {health && (
        <>
          <h3 style={{ fontSize: '15px', fontWeight: 600, marginBottom: '10px', color: 'var(--text-dim)' }}>System</h3>
          <Card>
            <div style={{ display: 'flex', gap: '20px', fontSize: '13px' }}>
              <span>Postgres: <Badge status={health.postgres} /></span>
              <span>Redis: <Badge status={health.redis} /></span>
            </div>
            <div style={{ fontSize: '12px', color: 'var(--text-dim)', marginTop: '8px' }}>
              Uptime: {Math.round(health.uptime_seconds / 60)}m
            </div>
          </Card>
        </>
      )}

      {/* Recent Tasks */}
      <h3 style={{ fontSize: '15px', fontWeight: 600, marginBottom: '10px', marginTop: '8px', color: 'var(--text-dim)' }}>Recent Tasks</h3>
      {(tasks || []).map(t => (
        <Card key={t.id} onClick={() => nav('/tasks')}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <span style={{ fontSize: '13px', fontWeight: 500 }}>{t.title}</span>
            <Badge status={t.status} />
          </div>
          <div style={{ fontSize: '11px', color: 'var(--text-dim)', marginTop: '4px' }}>
            {t.task_type} · Priority {t.priority}
          </div>
        </Card>
      ))}
    </div>
  );
}
