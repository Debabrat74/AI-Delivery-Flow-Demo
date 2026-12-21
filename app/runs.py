import uuid
from datetime import datetime

from app import jira, records
from app.stages import STAGES, run_stage


class NotFound(Exception):
    pass


class Conflict(Exception):
    pass


_RUNS: dict[str, dict] = {}


def create_run(requirement: str) -> dict:
    """Start a run. The requirement stage is the input, so it is approved right away."""
    run_id = uuid.uuid4().hex[:8]
    run = {
        "id": run_id,
        "requirement": requirement,
        "current": 1,
        "status": "ready",
        "jira_epic": None,
        "history": [
            {"stage": STAGES[0][0], "kind": STAGES[0][1], "output": requirement, "approved": True}
        ],
    }
    _RUNS[run_id] = run
    records.write_record(run)
    return run


def get_run(run_id: str) -> dict:
    run = _RUNS.get(run_id)
    if run is None:
        raise NotFound(run_id)
    return run


def advance(run_id: str) -> dict:
    run = get_run(run_id)
    if run["status"] == "done":
        raise Conflict("This run is already done.")
    if run["status"] != "ready":
        raise Conflict("Approve the current step before moving on.")
    name, kind = STAGES[run["current"]]
    previous = run["history"][-1]["output"]
    output = run_stage(name, kind, run["requirement"], previous)
    run["history"].append({"stage": name, "kind": kind, "output": output, "approved": False})
    run["status"] = "waiting_approval"
    records.write_record(run)
    return run


def _created_note(label: str, keys: list) -> str:
    """Text shown in the panel: what was created, with a clickable address when Jira is connected."""
    if not jira.is_configured():
        return f"{label}: {', '.join(keys)} (simulated, Jira not connected)"
    links = "\n".join(f"Open in Jira: {jira.browse_url(k)}" for k in keys)
    return f"{label}: {', '.join(keys)}\n{links}"


def _push_to_jira(stage: str, output: str, run: dict) -> str:
    """Create the Jira items for an approved step. Raises JiraError if Jira refuses."""
    if stage == "epic":
        key = jira.create_epic(jira.title_from(output), output)
        run["jira_epic"] = key
        return _created_note("Jira epic created", [key])
    if stage == "stories":
        keys = [
            jira.create_story(jira.title_from(story), story, run.get("jira_epic"))
            for story in jira.split_stories(output)
        ]
        return _created_note("Jira stories created", keys)
    return ""


def approve(run_id: str) -> dict:
    run = get_run(run_id)
    if run["status"] != "waiting_approval":
        raise Conflict("Nothing is waiting for approval.")
    entry = run["history"][-1]
    # Jira runs first. If it fails, the step stays waiting, so nothing is approved
    # that didn't reach Jira. (If a later story fails after earlier ones were created,
    # the earlier ones remain in Jira. That's a known limit of this demo.)
    note = _push_to_jira(entry["stage"], entry["output"], run)
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    if not note and entry["kind"] == "human":
        note = f"Approved by a person on {stamp}."
    elif not note and entry["kind"] == "tool":
        note = f"Approved on {stamp}. Simulated only: nothing was created in a real system yet."
    if note:
        entry["output"] += "\n\n" + note
    entry["approved"] = True
    run["current"] += 1
    run["status"] = "done" if run["current"] >= len(STAGES) else "ready"
    records.write_record(run)
    return run
