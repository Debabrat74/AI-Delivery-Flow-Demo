from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_home_page_serves_the_flow():
    response = client.get("/")
    assert response.status_code == 200
    assert "AI Delivery Flow Demo" in response.text


def test_stages_endpoint_lists_all_eleven():
    data = client.get("/stages").json()
    assert len(data) == 11
    assert data[0] == {"name": "requirement", "kind": "human"}
    assert data[-1] == {"name": "rollout", "kind": "human"}
