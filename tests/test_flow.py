from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def _new_run():
    return client.post("/runs", json={"requirement": "Add a reorder reminder for milk"}).json()


def test_happy_path_reaches_done():
    run_id = _new_run()["id"]
    for _ in range(10):  # stages 1 to 10 after the requirement
        assert client.post(f"/runs/{run_id}/advance").status_code == 200
        assert client.post(f"/runs/{run_id}/approve").status_code == 200
    final = client.get(f"/runs/{run_id}").json()
    assert final["status"] == "done"
    assert len(final["history"]) == 11
    assert all(step["approved"] for step in final["history"])


def test_cannot_approve_before_advance():
    run_id = _new_run()["id"]
    assert client.post(f"/runs/{run_id}/approve").status_code == 409


def test_cannot_advance_twice_without_approval():
    run_id = _new_run()["id"]
    assert client.post(f"/runs/{run_id}/advance").status_code == 200
    assert client.post(f"/runs/{run_id}/advance").status_code == 409


def test_cannot_advance_after_done():
    run_id = _new_run()["id"]
    for _ in range(10):
        client.post(f"/runs/{run_id}/advance")
        client.post(f"/runs/{run_id}/approve")
    assert client.post(f"/runs/{run_id}/advance").status_code == 409


def test_unknown_run_is_404():
    assert client.get("/runs/missing").status_code == 404
    assert client.post("/runs/missing/advance").status_code == 404


def test_short_requirement_is_rejected():
    assert client.post("/runs", json={"requirement": "hi"}).status_code == 422
