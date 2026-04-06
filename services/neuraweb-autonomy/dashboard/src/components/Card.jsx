import React from 'react';

const style = {
  background: 'var(--bg-card)',
  borderRadius: 'var(--radius)',
  padding: '16px',
  marginBottom: '12px',
  border: '1px solid var(--border)',
};

export default function Card({ children, onClick, ...props }) {
  return (
    <div style={{ ...style, cursor: onClick ? 'pointer' : 'default' }} onClick={onClick} {...props}>
      {children}
    </div>
  );
}
