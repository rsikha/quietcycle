"""Tests for persistent Pomodoro history storage."""

import json

from pythonpomodoro.history import load_history, save_history


def test_load_missing_history(tmp_path):
    assert load_history(tmp_path / "missing.json") == []


def test_save_and_load_history(tmp_path):
    path = tmp_path / "history.json"
    sessions = [{"task": "Write tests", "duration_minutes": 25}]

    save_history(path, sessions)

    assert json.loads(path.read_text(encoding="utf-8")) == sessions
    assert load_history(path) == sessions


def test_load_rejects_invalid_format(tmp_path):
    path = tmp_path / "history.json"
    path.write_text('{"task": "not a list"}', encoding="utf-8")

    try:
        load_history(path)
    except RuntimeError:
        pass
    else:
        raise AssertionError("invalid history format should raise RuntimeError")
