from types import SimpleNamespace

from app import drafter


def test_uses_text_block_when_thinking_comes_first(monkeypatch):
    reply = SimpleNamespace(content=[
        SimpleNamespace(type="thinking", thinking="working it out"),
        SimpleNamespace(type="text", text="Draft here"),
    ])

    class FakeMessages:
        def create(self, **kwargs):
            return reply

    class FakeClient:
        def __init__(self, api_key):
            self.messages = FakeMessages()

    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    monkeypatch.setattr(drafter, "Anthropic", FakeClient)
    assert drafter.draft("prd", "Add a reminder", "") == "Draft here"


def test_clear_message_when_reply_has_no_text(monkeypatch):
    import pytest

    reply = SimpleNamespace(content=[SimpleNamespace(type="thinking", thinking="still thinking")])

    class FakeMessages:
        def create(self, **kwargs):
            return reply

    class FakeClient:
        def __init__(self, api_key):
            self.messages = FakeMessages()

    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    monkeypatch.setattr(drafter, "Anthropic", FakeClient)
    with pytest.raises(RuntimeError, match="run this step again"):
        drafter.draft("prd", "Add a reminder", "")
