from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app import runs

app = FastAPI(title="AI Delivery Flow Demo")


class NewRun(BaseModel):
    requirement: str = Field(min_length=5, max_length=2000)


def _call(fn, run_id: str):
    try:
        return fn(run_id)
    except runs.NotFound:
        raise HTTPException(status_code=404, detail="Run not found")
    except runs.Conflict as exc:
        raise HTTPException(status_code=409, detail=str(exc))


@app.get("/health")
def health():
    return {"status": "ok"}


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
    return _call(runs.approve, run_id)
