from app import github, runs


def _fake_runs(monkeypatch, workflow_runs):
    monkeypatch.setattr(github, "_request", lambda method, path, body=None: {"workflow_runs": workflow_runs})


def test_no_run_yet(monkeypatch):
    _fake_runs(monkeypatch, [])
    assert github.latest_test_run("ai/run-1")["state"] == "none"


def test_running(monkeypatch):
    _fake_runs(monkeypatch, [{"status": "in_progress", "html_url": "https://example.com/run/1"}])
    assert github.latest_test_run("ai/run-1")["state"] == "running"


def test_passed(monkeypatch):
    _fake_runs(monkeypatch, [{"status": "completed", "conclusion": "success", "html_url": "https://example.com/run/2"}])
    assert github.latest_test_run("ai/run-1")["state"] == "passed"


def test_failed(monkeypatch):
    _fake_runs(monkeypatch, [{"status": "completed", "conclusion": "failure", "html_url": "https://example.com/run/3"}])
    assert github.latest_test_run("ai/run-1")["state"] == "failed"


def test_tests_need_a_branch(monkeypatch):
    monkeypatch.setenv("GITHUB_TOKEN", "test-token")
    run = runs.create_run("Change the grey Not started cards to Amber")
    runs.get_run(run["id"])["current"] = 6  # the test step
    try:
        runs.advance(run["id"])
        raised = False
    except runs.Conflict:
        raised = True
    assert raised


def test_only_the_merge_commit_counts(monkeypatch):
    _fake_runs(monkeypatch, [
        {"status": "completed", "conclusion": "failure", "head_sha": "old", "html_url": "https://example.com/run/4"},
        {"status": "completed", "conclusion": "success", "head_sha": "merge", "html_url": "https://example.com/run/5"},
    ])
    assert github.latest_test_run("main", "merge", "CI")["state"] == "passed"


def test_no_run_for_the_merge_commit_yet(monkeypatch):
    _fake_runs(monkeypatch, [
        {"status": "completed", "conclusion": "success", "head_sha": "old", "html_url": "https://example.com/run/6"},
    ])
    assert github.latest_test_run("main", "merge", "CI")["state"] == "none"


def test_workflow_name_is_part_of_the_request(monkeypatch):
    paths = []
    def fake_request(method, path, body=None):
        paths.append(path)
        return {"workflow_runs": []}
    monkeypatch.setattr(github, "_request", fake_request)
    github.latest_test_run("main", "abc", "Deploy", workflow="deploy.yml")
    assert paths == ["/actions/workflows/deploy.yml/runs?branch=main&per_page=10"]
