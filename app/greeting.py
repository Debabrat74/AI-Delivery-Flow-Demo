def greet(name: str) -> str:
    """Return a friendly greeting. A blank name falls back to 'there'."""
    cleaned = name.strip()
    if not cleaned:
        return "Hello, there!"
    return f"Hello, {cleaned}!"
