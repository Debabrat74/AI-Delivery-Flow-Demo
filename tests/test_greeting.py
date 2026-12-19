from app.greeting import greet


def test_greets_by_name():
    assert greet("Deb") == "Hello, Deb!"


def test_trims_spaces():
    assert greet("  Deb  ") == "Hello, Deb!"


def test_blank_name_falls_back():
    assert greet("   ") == "Hello, there!"
