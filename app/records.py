import json
from pathlib import Path

# One Markdown file per run, rewritten each time the run changes.
RECORDS_DIR = Path(__file__).resolve().parent.parent / "docs" / "runs"

LABELS = {
    "requirement": "Business requirement",
    "prd": "PRD",
    "epic": "Jira epic",
    "stories": "Jira stories and tests",
    "dev": "Dev change",
    "pr": "Pull request",
    "test": "Tests",
    "merge": "Merge",
    "ci": "CI",
    "cd": "CD deploy",
    "rollout": "Rollout",
}


def write_record(run: dict) -> Path:
    """Save the whole run as a readable document, so it survives a restart."""
    RECORDS_DIR.mkdir(parents=True, exist_ok=True)
    lines = [f"# Delivery run {run['id']}", "", f"**Status:** {run['status']}", ""]
    if run.get("jira_epic"):
        lines += [f"**Jira epic:** {run['jira_epic']}", ""]
    for number, entry in enumerate(run["history"], start=1):
        label = LABELS.get(entry["stage"], entry["stage"])
        state = "approved" if entry["approved"] else "waiting for approval"
        lines += [f"## {number}. {label} ({state})", "", entry["output"], ""]
    path = RECORDS_DIR / f"{run['id']}.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    # The data copy is what the app reads back after a restart.
    (RECORDS_DIR / f"{run['id']}.json").write_text(json.dumps(run, indent=2), encoding="utf-8")
    return path


def load_records() -> list:
    """Read every saved run back from its data copy."""
    if not RECORDS_DIR.exists():
        return []
    runs = []
    for path in sorted(RECORDS_DIR.glob("*.json")):
        try:
            runs.append(json.loads(path.read_text(encoding="utf-8")))
        except (ValueError, OSError):
            continue
    return runs
