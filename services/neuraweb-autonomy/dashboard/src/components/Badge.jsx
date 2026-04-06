import React from 'react';

const colorMap = {
  pending: '#f59e0b',
  assigned: '#3b82f6',
  in_progress: '#8b5cf6',
  awaiting_approval: '#f97316',
  completed: '#22c55e',
  failed: '#ef4444',
  cancelled: '#6b7280',
  // agent statuses
  idle: '#22c55e',
  busy: '#f59e0b',
  offline: '#6b7280',
  error: '#ef4444',
  // approval statuses
  approved: '#22c55e',
  rejected: '#ef4444',
  // lead statuses
  new: '#3b82f6',
  contacted: '#f59e0b',
  qualified: '#8b5cf6',
  proposal: '#f97316',
  won: '#22c55e',
  lost: '#6b7280',
  // health
  healthy: '#22c55e',
  degraded: '#f59e0b',
  unhealthy: '#ef4444',
};

export default function Badge({ status }) {
  const color = colorMap[status] || '#6b7280';
  return (
    <span style={{
      display: 'inline-block', fontSize: '11px', fontWeight: 600,
      padding: '2px 8px', borderRadius: '10px',
      background: `${color}22`, color, textTransform: 'uppercase',
      letterSpacing: '0.5px',
    }}>
      {status?.replace(/_/g, ' ')}
    </span>
  );
}
