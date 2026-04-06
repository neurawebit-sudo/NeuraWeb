import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { login } from '../utils/api';
import Button from '../components/Button';

export default function Login() {
  const [email, setEmail] = useState('admin@neuraweb.local');
  const [password, setPassword] = useState('admin123');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const nav = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    try {
      await login(email, password);
      nav('/');
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{
      display: 'flex', alignItems: 'center', justifyContent: 'center',
      minHeight: '100vh', padding: '20px', background: 'var(--bg)',
    }}>
      <form onSubmit={handleSubmit} style={{
        width: '100%', maxWidth: '360px', background: 'var(--bg-card)',
        borderRadius: 'var(--radius)', padding: '32px 24px',
        border: '1px solid var(--border)',
      }}>
        <h1 style={{ fontSize: '22px', fontWeight: 700, color: 'var(--accent)', marginBottom: '4px', textAlign: 'center' }}>
          NeuraWeb AI
        </h1>
        <p style={{ color: 'var(--text-dim)', fontSize: '13px', textAlign: 'center', marginBottom: '24px' }}>
          Autonomous Operations Dashboard
        </p>
        {error && <p style={{ color: 'var(--danger)', fontSize: '13px', marginBottom: '12px', textAlign: 'center' }}>{error}</p>}
        <div style={{ marginBottom: '16px' }}>
          <label style={{ fontSize: '13px', color: 'var(--text-dim)', display: 'block', marginBottom: '4px' }}>Email</label>
          <input type="email" value={email} onChange={e => setEmail(e.target.value)} required />
        </div>
        <div style={{ marginBottom: '24px' }}>
          <label style={{ fontSize: '13px', color: 'var(--text-dim)', display: 'block', marginBottom: '4px' }}>Password</label>
          <input type="password" value={password} onChange={e => setPassword(e.target.value)} required />
        </div>
        <Button style={{ width: '100%' }} disabled={loading}>
          {loading ? 'Signing in...' : 'Sign In'}
        </Button>
      </form>
    </div>
  );
}
