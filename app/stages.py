# The delivery stages, in order. Each stage has a kind:
#   human = a person does the work
#   ai    = the AI drafts the output, and a person approves it
#   tool  = a system (Jira, GitHub, CI/CD) does the work, and a person approves it
from app.drafter import draft

STAGES = [
    ("requirement", "human"),
    ("prd", "ai"),
    ("epic", "ai"),
    ("stories", "ai"),
    ("dev", "ai"),
    ("pr", "ai"),
    ("test", "tool"),
    ("merge", "human"),
    ("ci", "tool"),
    ("cd", "tool"),
    ("rollout", "human"),
]


def run_stage(name: str, kind: str, requirement: str, previous_output: str) -> str:
    """Do the work for one stage. AI stages call the drafter; the rest are placeholders for now."""
    if kind == "ai":
        return draft(name, requirement, previous_output)
    if kind == "tool":
        return f"Simulated '{name}' step (no real system called yet)"
    return f"Waiting for a person to complete '{name}'"
