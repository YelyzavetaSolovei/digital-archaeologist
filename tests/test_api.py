import httpx
import pytest
from time import perf_counter

from archaeologist.api import app


pytestmark = pytest.mark.anyio


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture
async def client():
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://test"
    ) as test_client:
        yield test_client


async def test_classify_success_returns_exact_assessment(client):
    response = await client.post("/finds/classify", json={"sample_id": "sample-accepted"})
    assert response.status_code == 200
    assert response.json() == {
        "sample_id": "sample-accepted",
        "age_years": 750.0,
        "uncertainty_years": 30.0,
        "epoch": "after 1000 BCE",
        "status": "accepted",
    }


async def test_lab_business_error_is_400_without_traceback(client):
    response = await client.post("/finds/classify", json={"sample_id": "lab-error"})
    assert response.status_code == 400
    assert response.json() == {"detail": "laboratory rejected sample"}
    assert "Traceback" not in response.text


@pytest.mark.parametrize(
    "sample_id", ["", "../../etc/passwd; DROP TABLE finds", "x" * 65]
)
async def test_invalid_sample_id_is_422_without_traceback(sample_id, client):
    response = await client.post("/finds/classify", json={"sample_id": sample_id})
    assert response.status_code == 422
    assert "Traceback" not in response.text


async def test_health_endpoint(client):
    response = await client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


async def test_five_second_lab_hang_returns_gateway_timeout(monkeypatch, client):
    monkeypatch.setenv("LAB_HANG_SECONDS", "5")
    monkeypatch.setenv("LAB_TIMEOUT_SECONDS", "0.05")
    started = perf_counter()
    response = await client.post("/finds/classify", json={"sample_id": "timeout-test"})
    elapsed = perf_counter() - started
    assert response.status_code == 504
    assert elapsed < 0.5
    assert response.json() == {"detail": "Laboratory request timed out"}
    assert "Traceback" not in response.text
