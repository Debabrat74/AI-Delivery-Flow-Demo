import os

from anthropic import Anthropic

PROMPTS = {
    "prd": "Write a short product requirements doc: problem, users, goals, three requirements, and out of scope. Under 150 words.",
    "epic": "Write a Jira epic: a one-line title, then a three-sentence description. Base it on the PRD.",
    "stories": "Write three Jira user stories from the epic. Each has an 'As a / I want / so that' line and three Given/When/Then test conditions.",
    "dev": "Propose one small code change to the sample app (a Python greeting function and its tests). Name the file and show the change as a short diff.",
    "pr": "Write a GitHub pull request: a title, then four bullet points describing the change and how it was tested.",
}


def draft(stage: str, requirement: str, previous_output: str) -> str:
    """Ask Claude for one stage's draft. Without an API key, return a placeholder."""
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        return f"Draft for '{stage}' (placeholder: no ANTHROPIC_API_KEY set)"
    client = Anthropic(api_key=api_key)
    model = os.environ.get("CLAUDE_MODEL", "claude-haiku-5-5")
    message = client.messages.create(
        model=model,
        max_tokens=1000,
        system="You are a product manager's assistant. Be brief and concrete.",
        messages=[
            {
                "role": "user",
                "content": f"{PROMPTS[stage]}\n\nRequirement: {requirement}\n\nPrevious output: {previous_output[:4000]}",
            }
        ],
    )
    # Newer models can send a "thinking" block first. Use the block that holds the written text.
    text_blocks = [block for block in message.content if getattr(block, "type", "") == "text"]
    if not text_blocks:
        raise RuntimeError("The AI reply contained no text.")
    return text_blocks[0].text
