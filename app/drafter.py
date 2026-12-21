import os

from anthropic import Anthropic

PROMPTS = {
    "prd": "Write a short product requirements doc: problem, users, goals, three requirements, and out of scope. Under 150 words.",
    "epic": "Write a Jira epic: a one-line title, then a three-sentence description. Base it on the PRD.",
    "stories": "Write three Jira user stories from the epic. Each has an 'As a / I want / so that' line and three Given/When/Then test conditions.",
    "dev": ("Propose one small change to app/static/flow.html, the Flow Page of this demo. "
            "Its CSS has a rule .s-pending{opacity:.6} that fades the cards whose status is Not started, "
            "so those cards look grey and faded. Propose a change to that rule that gives Not started cards "
            "a light amber background (for example #FEF3C7) with full opacity. Text on those cards must still "
            "meet a 4.5:1 contrast ratio, so do not use bright amber as a background. "
            "Return three things: the file name, the exact existing text to replace (copied character for character), "
            "and the exact new text. Keep it to one change and do not touch any other file."),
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
