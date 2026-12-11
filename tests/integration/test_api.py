import pytest
from httpx import ASGITransport, AsyncClient

from mini_mes.main import app


@pytest.mark.asyncio
async def test_health_check():
    """Testa se a API está respondendo corretamente no endpoint /health."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/health")

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["app"] == "Mini-MES OEE"
