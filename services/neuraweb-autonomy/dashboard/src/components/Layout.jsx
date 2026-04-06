import React from 'react';
import { NavLink, Outlet } from 'react-router-dom';
import { logout, getUser } from '../utils/api';

const navItems = [
  { to: '/', icon: '◉', label: 'Overview' },
  { to: '/agents', icon: '⚙', label: 'Agents' },
  { to: '/tasks', icon: '☐', label: 'Tasks' },
  { to: '/approvals', icon: '✓', label: 'Approvals' },
  { to: '/leads', icon: '◈', label: 'Leads' },
  { to: '/health', icon: '♥', label: 'Health' },
  { to: '/settings', icon: '⚡', label: 'Settings' },
];

const styles = {
  container: {
    display: 'flex', flexDirection: 'column', height: '100%',
    paddingTop: 'var(--safe-top)', paddingBottom: 'var(--safe-bottom)',
  },
  header: {
    display: 'flex', justifyContent: 'space-between', alignItems: 'center',
    padding: '12px 16px', borderBottom: '1px solid var(--border)',
    background: 'var(--bg-card)', position: 'sticky', top: 0, zIndex: 10,
  },
  logo: { fontSize: '16px', fontWeight: 700, color: 'var(--accent)' },
  logoutBtn: {
    background: 'none', color: 'var(--text-dim)', fontSize: '13px',
    padding: '6px 10px', borderRadius: '6px', border: '1px solid var(--border)',
  },
  main: { flex: 1, overflow: 'auto', padding: '16px' },
  nav: {
    display: 'flex', justifyContent: 'space-around', alignItems: 'center',
    padding: '8px 4px 12px', borderTop: '1px solid var(--border)',
    background: 'var(--bg-card)', position: 'sticky', bottom: 0,
    overflowX: 'auto', gap: '2px',
  },
  navItem: {
    display: 'flex', flexDirection: 'column', alignItems: 'center',
    fontSize: '10px', color: 'var(--text-dim)', padding: '4px 8px',
    borderRadius: '8px', textDecoration: 'none', minWidth: '48px',
    transition: 'color 0.15s',
  },
  navItemActive: {
    color: 'var(--accent)', fontWeight: 600,
  },
  navIcon: { fontSize: '18px', marginBottom: '2px' },
};

export default function Layout() {
  const user = getUser();
  return (
    <div style={styles.container}>
      <header style={styles.header}>
        <span style={styles.logo}>NeuraWeb AI</span>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <span style={{ fontSize: '12px', color: 'var(--text-dim)' }}>{user?.email}</span>
          <button style={styles.logoutBtn} onClick={logout}>Logout</button>
        </div>
      </header>
      <main style={styles.main}><Outlet /></main>
      <nav style={styles.nav}>
        {navItems.map(n => (
          <NavLink
            key={n.to}
            to={n.to}
            style={({ isActive }) => ({ ...styles.navItem, ...(isActive ? styles.navItemActive : {}) })}
          >
            <span style={styles.navIcon}>{n.icon}</span>
            {n.label}
          </NavLink>
        ))}
      </nav>
    </div>
  );
}
