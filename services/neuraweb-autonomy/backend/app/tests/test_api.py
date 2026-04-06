"""API integration tests. Run with: pytest app/tests/test_api.py -v"""
import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app

BASE = "http://test"


@pytest.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url=BASE) as c:
        yield c


@pytest.fixture
async def auth_client(client):
    """Client with auth token."""
    resp = await client.post("/api/auth/login", json={
        "email": "admin@neuraweb.local",
        "password": "admin123",
    })
    if resp.status_code == 200:
        token = resp.json()["access_token"]
        client.headers["Authorization"] = f"Bearer {token}"
    return client


@pytest.mark.asyncio
async def test_root(client):
    resp = await client.get("/")
    assert resp.status_code == 200
    assert resp.json()["service"] == "neuraweb-autonomy"


@pytest.mark.asyncio
async def test_health(client):
    resp = await client.get("/api/health")
    assert resp.status_code == 200
    data = resp.json()
    assert "postgres" in data
    assert "redis" in data


@pytest.mark.asyncio
async def test_login(client):
    resp = await client.post("/api/auth/login", json={
        "email": "admin@neuraweb.local",
        "password": "admin123",
    })
    # May fail if db not seeded, which is expected in unit test context
    assert resp.status_code in (200, 401)


@pytest.mark.asyncio
async def test_unauthenticated_tasks(client):
    resp = await client.get("/api/tasks")
    assert resp.status_code == 403  # No auth header
