from fastapi.testclient import TestClient

from api.main import app

client = TestClient(app)


def test_health_check() -> None:
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_helloworld() -> None:
    response = client.get("/helloworld")
    assert response.status_code == 200
    assert response.json() == {"status": "Hello World!"}
