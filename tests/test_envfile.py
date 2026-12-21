import os

from app.envfile import load_env_file


def test_reads_new_values_and_keeps_values_already_set(tmp_path, monkeypatch):
    settings = tmp_path / ".env"
    settings.write_text("# a comment\nENVFILE_TEST_NEW=hello\nENVFILE_TEST_KEEP=from-file\n", encoding="utf-8")
    monkeypatch.setenv("ENVFILE_TEST_KEEP", "from-window")
    try:
        load_env_file(settings)
        assert os.environ["ENVFILE_TEST_NEW"] == "hello"
        assert os.environ["ENVFILE_TEST_KEEP"] == "from-window"
    finally:
        os.environ.pop("ENVFILE_TEST_NEW", None)


def test_missing_file_is_ignored(tmp_path):
    load_env_file(tmp_path / "nope.env")
