from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

from app import github, jira, runs
from app.envfile import ENV_FILE, load_env_file
from app.stages import STAGES

# Read the project's .env settings file (if present) before anything uses them.
load_env_file(ENV_FILE)
runs.restore_runs()

app = FastAPI(title="AI Delivery Flow Demo")

FLOW_PAGE = Path(__file__).parent / "static" / "flow.html"


class NewRun(BaseModel):
    requirement: str = Field(min_length=5, max_length=2000)


def _call(fn, run_id: str):
    try:
        return fn(run_id)
    except github.GitHubError as exc:
        raise HTTPException(status_code=502, detail=str(exc))
    except runs.NotFound:
        raise HTTPException(status_code=404, detail="Run not found")
    except runs.Conflict as exc:
        raise HTTPException(status_code=409, detail=str(exc))


@app.get("/", response_class=HTMLResponse)
def flow_page():
    return FLOW_PAGE.read_text(encoding="utf-8")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/stages")
def list_stages():
    return [{"name": name, "kind": kind} for name, kind in STAGES]


@app.get("/jira/status")
def jira_status():
    try:
        return jira.check_connection()
    except jira.JiraError as exc:
        return {"configured": True, "ok": False, "message": str(exc)}


@app.get("/github/status")
def github_status():
    try:
        return github.check_connection()
    except github.GitHubError as exc:
        return {"configured": True, "ok": False, "message": str(exc)}


@app.post("/runs", status_code=201)
def create_run(body: NewRun):
    return runs.create_run(body.requirement)


@app.get("/runs/{run_id}")
def get_run(run_id: str):
    return _call(runs.get_run, run_id)


@app.post("/runs/{run_id}/advance")
def advance(run_id: str):
    return _call(runs.advance, run_id)


@app.post("/runs/{run_id}/approve")
def approve(run_id: str):
    try:
        return runs.approve(run_id)
    except runs.NotFound:
        raise HTTPException(status_code=404, detail="Run not found")
    except runs.Conflict as exc:
        raise HTTPException(status_code=409, detail=str(exc))
    except jira.JiraError as exc:
        raise HTTPException(status_code=502, detail=str(exc))
    except github.GitHubError as exc:
        raise HTTPException(status_code=502, detail=str(exc))
