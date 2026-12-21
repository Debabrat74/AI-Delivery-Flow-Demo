from fastapi.testclient import TestClient

from app import records
from app.main import app

client = TestClient(app)


def test_run_document_is_created_and_updated():
    run = client.post("/runs", json={"requirement": "Add a reorder reminder for milk"}).json()
    path = records.RECORDS_DIR / f"{run['id']}.md"
    assert path.exists()
    assert "Add a reorder reminder for milk" in path.read_text(encoding="utf-8")

    client.post(f"/runs/{run['id']}/advance")
    assert "waiting for approval" in path.read_text(encoding="utf-8")

    client.post(f"/runs/{run['id']}/approve")
    text = path.read_text(encoding="utf-8")
    assert "PRD (approved)" in text
