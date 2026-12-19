# The delivery stages, in order. Each stage has a kind:
#   human = a person does the work
#   ai    = the AI drafts the output, and a person approves it
#   tool  = a system (Jira, GitHub, CI/CD) does the work, and a person approves it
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


def run_stage(name: str, kind: str, requirement: str) -> str:
    """Do the work for one stage. Placeholder output until the AI and tools are connected."""
    if kind == "ai":
        return f"Draft for '{name}' based on: {requirement[:80]}"
    if kind == "tool":
        return f"Simulated '{name}' step (no real system called yet)"
    return f"Waiting for a person to complete '{name}'"
