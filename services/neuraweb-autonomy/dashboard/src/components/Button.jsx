import React from 'react';

const variants = {
  primary: { background: 'var(--accent)', color: '#fff' },
  success: { background: 'var(--success)', color: '#fff' },
  danger: { background: 'var(--danger)', color: '#fff' },
  ghost: { background: 'transparent', color: 'var(--text-dim)', border: '1px solid var(--border)' },
};

export default function Button({ variant = 'primary', children, style: s, ...props }) {
  const v = variants[variant] || variants.primary;
  return (
    <button
      style={{
        padding: '10px 16px', borderRadius: '8px', fontWeight: 600,
        fontSize: '14px', border: 'none', ...v, ...s,
      }}
      {...props}
    >
      {children}
    </button>
  );
}
