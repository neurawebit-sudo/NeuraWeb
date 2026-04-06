const API = import.meta.env.VITE_API_URL || 'http://localhost:8000';
const WS_URL = import.meta.env.VITE_WS_URL || 'ws://localhost:8000';

function getToken() {
  return localStorage.getItem('token');
}

function headers() {
  const h = { 'Content-Type': 'application/json' };
  const t = getToken();
  if (t) h['Authorization'] = `Bearer ${t}`;
  return h;
}

export async function api(path, opts = {}) {
  const res = await fetch(`${API}${path}`, {
    headers: headers(),
    ...opts,
  });
  if (res.status === 401) {
    localStorage.removeItem('token');
    window.location.href = '/login';
    throw new Error('Unauthorized');
  }
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || 'Request failed');
  }
  return res.json();
}

export function get(path) { return api(path); }
export function post(path, data) { return api(path, { method: 'POST', body: JSON.stringify(data) }); }
export function patch(path, data) { return api(path, { method: 'PATCH', body: JSON.stringify(data) }); }

export function connectWS(onMessage) {
  const token = getToken();
  if (!token) return null;
  const ws = new WebSocket(`${WS_URL}/ws`);
  ws.onopen = () => ws.send('ping');
  ws.onmessage = (e) => {
    try { onMessage(JSON.parse(e.data)); } catch {}
  };
  ws.onclose = () => {
    // Reconnect after 3s
    setTimeout(() => connectWS(onMessage), 3000);
  };
  return ws;
}

export async function login(email, password) {
  const data = await api('/api/auth/login', {
    method: 'POST',
    body: JSON.stringify({ email, password }),
  });
  localStorage.setItem('token', data.access_token);
  localStorage.setItem('user', JSON.stringify({ id: data.user_id, email: data.email, role: data.role }));
  return data;
}

export function logout() {
  localStorage.removeItem('token');
  localStorage.removeItem('user');
  window.location.href = '/login';
}

export function getUser() {
  try { return JSON.parse(localStorage.getItem('user')); } catch { return null; }
}

export function isLoggedIn() {
  return !!getToken();
}
